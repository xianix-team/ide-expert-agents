#!/usr/bin/env python3
"""Build a filled ISO 27001 asset checklist + threat model workbook from a spec JSON.

Usage:
    python build_workbook.py spec.json output.xlsx [--template path/to/template.xlsx] [--overwrite]

The template's own tabs (How to Use, 1. Assets, 2. Checklist, 3. Summary) are filled
only in their input cells; every template formula is left in place. Four tabs are
appended: 4. Threat Model, 5. Risk Criteria, 6. Open Questions, 7. Evidence Log.

The spec format is described in the agent's Spec Format section (spec-format.md). The script refuses to
build when a value is outside the template's dropdown lists, so fix the spec and rerun.
"""
import argparse
import json
import re
import sys
from copy import copy
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.cell_range import MultiCellRange

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = SKILL_DIR / "templates" / "product-security-checklist-template.xlsx"

# Template layout. Checked at start-up so a changed template fails loudly.
ASSET_SHEET, CHECK_SHEET, SUMMARY_SHEET, HOWTO_SHEET = "1. Assets", "2. Checklist", "3. Summary", "How to Use"
ASSET_FIRST_ROW, ASSET_LAST_ROW_TEMPLATE, ASSET_HEADER_ROW = 7, 46, 5
ASSET_COLS = {  # spec key -> column
    "name": "B", "type": "C", "description": "D", "data_held": "E", "classification": "F",
    "personal_data": "G", "owner": "H", "custodian": "I", "primary_users": "J", "location": "K",
    "iso_ref": "L", "can_access": "M", "client_env_access": "N", "confidentiality": "O",
    "integrity": "P", "availability": "Q", "contract_min_tier": "R", "rating_rationale": "T",
    "last_reviewed": "V",
}
EXPECTED_ASSET_HEADERS = {"B": "Asset name", "C": "Asset type", "N": "Client environment access",
                          "O": "Confidentiality", "S": "Tier (auto)", "U": "Next step (auto)"}

ARIAL = "Arial"
NAVY, BLUE, YELLOW, GREY = "FF1F3864", "FF2E75B6", "FFFFF2CC", "FFF2F2F2"
THIN = Side(style="thin", color="FFBFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEADER_FONT = Font(name=ARIAL, size=10, bold=True, color="FFFFFFFF")
HEADER_FILL = PatternFill("solid", fgColor=NAVY)
INPUT_FILL = PatternFill("solid", fgColor=YELLOW)
BODY_FONT = Font(name=ARIAL, size=10, color="FF000000")
BOLD_FONT = Font(name=ARIAL, size=10, bold=True, color="FF000000")
TITLE_FONT = Font(name=ARIAL, size=14, bold=True, color=NAVY)
NOTE_FONT = Font(name=ARIAL, size=10, italic=True, color="FF595959")
WRAP_TOP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="top", wrap_text=True)
HEAD_ALIGN = Alignment(wrap_text=True, vertical="center")

LEVELS = ["Low", "Moderate", "High"]
DECISIONS = ["To decide", "Treat", "Accept", "Transfer", "Avoid"]
CONFIDENCE = ["Verified", "Inferred", "To confirm"]
BASIS = ["Verified in source", "Stated by user", "Inferred"]
THREAT_EXTRA_BLANK_ROWS = 15
CLASSIFICATION_NOTE = ("Classification: Restricted. This tab describes security weaknesses. "
                       "Keep it in access-controlled storage and do not share it outside the product and security teams.")


class SpecError(Exception):
    pass


WARNINGS = []
COMMENT_LIMIT = 30000  # Excel allows 32,767 characters in a comment


def put(cell, value):
    """Write a spec value as data. Text that Excel would treat as a formula
    (starting with =, +, - or @) is forced to plain text, because spec values are
    drafted from repository content and documents, which are untrusted."""
    cell.value = value
    if isinstance(value, str) and value[:1] in "=+-@":
        cell.data_type = "s"
    return cell


def tier_formula(r):
    return (f'=IF(B{r}="","",IF(OR(COUNTA(O{r}:Q{r})<3,N{r}=""),"Incomplete","P"&MAX(IF(COUNTIF(O{r}:Q{r},"High")>0,'
            f'IF(N{r}="Production",4,3),IF(COUNTIF(O{r}:Q{r},"Moderate")>0,2,1)),IF(LEFT(R{r},1)="P",VALUE(RIGHT(R{r},1)),0))))')


def next_step_formula(r):
    return (f'=IF(S{r}="","",IF(S{r}="Incomplete","Finish ratings",IF(OR(S{r}="P3",S{r}="P4"),"Threat model now",'
            f'"Threat model later")&IF(C{r}="AI model / agent"," + AI threats","")))')


def as_text(v):
    if v is None:
        return None
    if isinstance(v, (list, tuple)):
        return "; ".join(str(x) for x in v if str(x).strip()) or None
    s = str(v).strip()
    return s or None


def as_date(v, field):
    if v in (None, ""):
        return None
    if isinstance(v, (date, datetime)):
        return v
    try:
        return datetime.strptime(str(v), "%Y-%m-%d")
    except ValueError:
        raise SpecError(f"{field}: '{v}' is not a date in YYYY-MM-DD format")


def dv_lists(ws):
    """Map each cell coordinate to the allowed values of its list validation."""
    allowed = {}
    for dv in ws.data_validations.dataValidation:
        if dv.type != "list" or not dv.formula1:
            continue
        values = [x.strip() for x in dv.formula1.strip('"').split(",")]
        for rng in dv.sqref.ranges:
            for row in range(rng.min_row, rng.max_row + 1):
                for col in range(rng.min_col, rng.max_col + 1):
                    allowed[(row, col)] = values
    return allowed


def check_template(wb):
    missing = [s for s in (HOWTO_SHEET, ASSET_SHEET, CHECK_SHEET, SUMMARY_SHEET) if s not in wb.sheetnames]
    if missing:
        raise SpecError(f"Template is missing tabs {missing}. Was the template changed? Update the script first.")
    ws = wb[ASSET_SHEET]
    for col, text in EXPECTED_ASSET_HEADERS.items():
        if (ws[f"{col}{ASSET_HEADER_ROW}"].value or "").strip() != text:
            raise SpecError(f"Template header {col}{ASSET_HEADER_ROW} is not '{text}'. Update the script for the new template.")
    if ws[f"B{ASSET_LAST_ROW_TEMPLATE + 1}"].value != "Total assets listed":
        raise SpecError("Template footer has moved (expected 'Total assets listed' in B47). Update the script.")
    for tab in ("4. Threat Model", "5. Risk Criteria", "6. Open Questions", "7. Evidence Log"):
        if tab in wb.sheetnames:
            raise SpecError(f"Template already has a '{tab}' tab. Use the clean template.")


def extend_asset_rows(wb, extra):
    """Make room for more than 40 assets: insert rows above the footer and repair
    every range, merge, validation, conditional format and summary reference."""
    ws = wb[ASSET_SHEET]
    old_last = ASSET_LAST_ROW_TEMPLATE
    new_last = old_last + extra
    insert_at = old_last + 1

    heights = {r: d.height for r, d in ws.row_dimensions.items() if r >= insert_at and d.height}
    merges_below = [m for m in list(ws.merged_cells.ranges) if m.min_row >= insert_at]
    for m in merges_below:
        ws.unmerge_cells(str(m))
    ws.insert_rows(insert_at, extra)
    for m in merges_below:
        ws.merge_cells(start_row=m.min_row + extra, start_column=m.min_col,
                       end_row=m.max_row + extra, end_column=m.max_col)
    for r in sorted(heights, reverse=True):
        ws.row_dimensions[r + extra].height = heights[r]
        ws.row_dimensions[r].height = None

    # New rows copy the look of the last template asset row.
    for r in range(insert_at, new_last + 1):
        ws.row_dimensions[r].height = ws.row_dimensions[old_last].height
        for col in range(1, 23):
            src = ws.cell(row=old_last, column=col)
            dst = ws.cell(row=r, column=col)
            dst.font, dst.fill, dst.border = copy(src.font), copy(src.fill), copy(src.border)
            dst.alignment, dst.number_format, dst.protection = copy(src.alignment), src.number_format, copy(src.protection)
        ws[f"A{r}"] = r - ASSET_FIRST_ROW + 1
        ws[f"S{r}"] = tier_formula(r)
        ws[f"U{r}"] = next_step_formula(r)

    # Footer formulas move down by `extra` and must cover the new rows.
    f0 = insert_at + extra  # 'Total assets listed' row
    ws[f"C{f0}"] = f"=COUNTA(B{ASSET_FIRST_ROW}:B{new_last})"
    ws[f"C{f0 + 1}"] = f'=COUNTIF(S{ASSET_FIRST_ROW}:S{new_last},"P3")+COUNTIF(S{ASSET_FIRST_ROW}:S{new_last},"P4")'
    ws[f"C{f0 + 2}"] = f'=COUNTIF(S{ASSET_FIRST_ROW}:S{new_last},"P4")'
    ws[f"C{f0 + 3}"] = f'=COUNTIF(S{ASSET_FIRST_ROW}:S{new_last},"Incomplete")'
    ws[f"C{f0 + 4}"] = f'=SUMPRODUCT((B{ASSET_FIRST_ROW}:B{new_last}<>"")*(TODAY()-V{ASSET_FIRST_ROW}:V{new_last}>90))'

    def stretch(ref):
        return re.sub(rf"([A-Z]+){old_last}\b", lambda m: f"{m.group(1)}{new_last}", ref)

    for dv in ws.data_validations.dataValidation:
        dv.sqref = MultiCellRange(stretch(str(dv.sqref)))
    old_cf = ws.conditional_formatting
    ws.conditional_formatting = ConditionalFormattingList()
    for cf in old_cf:
        for rule in cf.rules:
            ws.conditional_formatting.add(stretch(str(cf.sqref)), rule)

    summary = wb[SUMMARY_SHEET]
    for row in summary.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("=") and "'1. Assets'!" in c.value:
                c.value = re.sub(r"'1\. Assets'!(\$?)C(\$?)(\d+)",
                                 lambda m: f"'1. Assets'!{m.group(1)}C{m.group(2)}{int(m.group(3)) + extra}"
                                 if int(m.group(3)) > old_last else m.group(0), c.value)
    return new_last, f0


def write_meta(wb, meta):
    ws = wb[HOWTO_SHEET]
    for row, key in ((16, "project_name"), (17, "team_lead"), (18, "filled_by"), (19, "date")):
        val = meta.get(key)
        if key == "date":
            val = as_date(val, "meta.date")
            if val:
                ws[f"C{row}"].number_format = "yyyy-mm-dd"
        put(ws[f"C{row}"], as_text(val) if key != "date" else val)
    # Point readers at the appended tabs without disturbing the template text.
    if ws["B14"].value is None and ws["C14"].value is None:
        ws["B14"] = "Step 5"
        ws["B14"].font = Font(name=ARIAL, size=10, bold=True)
        ws["C14"] = ("Threat model tabs (4 to 7) were added for this product: '4. Threat Model' lists threats to the "
                     "P3 and P4 assets first, '5. Risk Criteria' explains the scoring, '6. Open Questions' lists what "
                     "still needs an answer, and '7. Evidence Log' records where each fact came from. "
                     "Treat tabs 4 to 7 as Restricted.")
        ws["C14"].font = Font(name=ARIAL, size=10)
        ws["C14"].alignment = WRAP_TOP
        ws.row_dimensions[14].height = 66


def write_assets(wb, assets, last_row):
    ws = wb[ASSET_SHEET]
    allowed = dv_lists(ws)
    errors = []
    for i, a in enumerate(assets):
        r = ASSET_FIRST_ROW + i
        if not as_text(a.get("name")):
            errors.append(f"assets[{i}]: name is required")
            continue
        for key, col in ASSET_COLS.items():
            if key == "last_reviewed":
                v = as_date(a.get(key), f"assets[{i}].last_reviewed")
                if v:
                    ws[f"{col}{r}"] = v
                    ws[f"{col}{r}"].number_format = "yyyy-mm-dd"
                continue
            v = as_text(a.get(key))
            if v is None:
                continue
            col_idx = ws[f"{col}1"].column
            opts = allowed.get((r, col_idx))
            if opts and v not in opts:
                errors.append(f"assets[{i}] ({a.get('name')}): {key} '{v}' is not one of {opts}")
                continue
            put(ws[f"{col}{r}"], v)
        notes = []
        if a.get("sources"):
            notes.append("Sources: " + as_text(a["sources"]))
        if a.get("to_confirm"):
            notes.append("To confirm: " + as_text(a["to_confirm"]))
        if notes:
            text = "\n".join(notes)
            if len(text) > COMMENT_LIMIT:
                WARNINGS.append(f"assets[{i}] ({a.get('name')}): sources and to-confirm notes were cut to "
                                f"{COMMENT_LIMIT} characters in the cell comment. The Evidence Log keeps the full record.")
                text = text[:COMMENT_LIMIT]
            cm = Comment(text, "Asset and threat model skill")
            cm.width, cm.height = 320, 160
            ws[f"B{r}"].comment = cm
    if errors:
        raise SpecError("Asset values don't fit the template:\n  " + "\n  ".join(errors))


def write_checklist(wb, answers):
    ws = wb[CHECK_SHEET]
    allowed = dv_lists(ws)
    rows = {str(ws[f"A{r}"].value).strip(): r for r in range(2, ws.max_row + 1)
            if ws[f"A{r}"].value is not None and ws[f"F{r}"].value}
    errors = []
    for i, ans in enumerate(answers):
        qid = str(ans.get("id", "")).strip()
        r = rows.get(qid)
        if not r:
            errors.append(f"checklist[{i}]: no question with ID '{qid}'")
            continue
        status = as_text(ans.get("status"))
        opts = allowed.get((r, 7), [])
        if status and status not in opts:
            errors.append(f"checklist {qid}: status '{status}' is not one of {opts}")
            continue
        if status in ("Yes", "Answered") and not (as_text(ans.get("evidence")) or as_text(ans.get("answer"))):
            errors.append(f"checklist {qid}: '{status}' needs an answer or evidence link")
            continue
        if status:
            put(ws[f"G{r}"], status)
        for key, col in (("answer", "H"), ("evidence", "I"), ("owner", "J")):
            v = as_text(ans.get(key))
            if v:
                put(ws[f"{col}{r}"], v)
        td = as_date(ans.get("target_date"), f"checklist {qid}.target_date")
        if td:
            ws[f"K{r}"] = td
            ws[f"K{r}"].number_format = "yyyy-mm-dd"
    if errors:
        raise SpecError("Checklist answers don't fit the template:\n  " + "\n  ".join(errors))


def style_header(ws, row, headers, widths):
    for i, (h, w) in enumerate(zip(headers, widths), start=1):
        c = ws.cell(row=row, column=i, value=h)
        c.font, c.fill, c.alignment, c.border = HEADER_FONT, HEADER_FILL, HEAD_ALIGN, BORDER
        ws.column_dimensions[c.column_letter].width = w
    ws.row_dimensions[row].height = 44


def body_cell(ws, row, col, value, input_cell=False, bold=False, center=False):
    c = put(ws.cell(row=row, column=col), value)
    c.font = BOLD_FONT if bold else BODY_FONT
    c.alignment = CENTER if center else WRAP_TOP
    c.border = BORDER
    if input_cell:
        c.fill = INPUT_FILL
    return c


def title_block(ws, title, subtitle):
    ws["A1"] = title
    ws["A1"].font = TITLE_FONT
    ws["A2"] = subtitle
    ws["A2"].font = NOTE_FONT
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws["A3"] = CLASSIFICATION_NOTE
    ws["A3"].font = Font(name=ARIAL, size=10, bold=True, color="FFC00000")
    ws.row_dimensions[2].height = 30


def add_list_validation(ws, values, rng):
    dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
    dv.add(rng)
    ws.add_data_validation(dv)


def write_threats(wb, threats, asset_count):
    ws = wb.create_sheet("4. Threat Model")
    title_block(ws, "Threat model",
                "One row per threat. Start with the assets whose Next step says 'Threat model now' (P3 and P4). "
                "Risk level and score calculate themselves from Likelihood and Impact (see '5. Risk Criteria'). "
                "Yellow cells are for the team to confirm or edit.")
    for rng in ("A2:T2", "A3:T3"):
        ws.merge_cells(rng)
    headers = ["ID", "System / component", "Threat", "Risk level (auto)", "Likelihood", "Impact", "Risk score (auto)",
               "Assets affected (# in 1. Assets)", "Category (STRIDE / AI / Compliance)", "How it could happen",
               "Controls in place today", "Controls planned, not yet live", "Gaps found", "Proposed treatment",
               "Treatment decision", "Risk owner", "Target date", "ISO 27001:2022 Annex A", "Evidence / source",
               "Confidence"]
    widths = [7, 22, 34, 12, 12, 11, 10, 14, 18, 40, 34, 30, 36, 40, 14, 18, 12, 16, 30, 12]
    hr = 4
    style_header(ws, hr, headers, widths)
    first = hr + 1
    total_rows = len(threats) + THREAT_EXTRA_BLANK_ROWS
    last = first + total_rows - 1
    errors = []
    for i in range(total_rows):
        r = first + i
        t = threats[i] if i < len(threats) else {}
        if t:
            for key in ("likelihood", "impact"):
                if as_text(t.get(key)) not in LEVELS:
                    errors.append(f"threats[{i}] ({t.get('id')}): {key} must be one of {LEVELS}")
            if as_text(t.get("decision")) and as_text(t.get("decision")) not in DECISIONS:
                errors.append(f"threats[{i}]: decision must be one of {DECISIONS}")
            if as_text(t.get("confidence")) and as_text(t.get("confidence")) not in CONFIDENCE:
                errors.append(f"threats[{i}]: confidence must be one of {CONFIDENCE}")
            for n in re.findall(r"\d+", as_text(t.get("assets")) or ""):
                if not 1 <= int(n) <= asset_count:
                    errors.append(f"threats[{i}] ({t.get('id')}): asset #{n} is not in 1. Assets (1 to {asset_count})")
        vals = [t.get("id"), t.get("system"), t.get("threat"), None, t.get("likelihood"), t.get("impact"), None,
                t.get("assets"), t.get("category"), t.get("scenario"), t.get("controls_live"),
                t.get("controls_planned"), t.get("gaps"), t.get("treatment"),
                t.get("decision") or ("To decide" if t else None), t.get("risk_owner"), None,
                t.get("annex_a"), t.get("evidence"), t.get("confidence")]
        inputs = {5, 6, 11, 12, 15, 16, 17, 20}
        for col, v in enumerate(vals, start=1):
            body_cell(ws, r, col, as_text(v) if col not in (17,) else None, input_cell=col in inputs,
                      bold=col == 3, center=col in (4, 5, 6, 7, 15, 20))
        td = as_date(t.get("target_date"), f"threats[{i}].target_date") if t else None
        ws.cell(row=r, column=17, value=td).number_format = "yyyy-mm-dd"
        ws[f"G{r}"] = (f'=IF(OR(E{r}="",F{r}=""),"",IF(E{r}="High",3,IF(E{r}="Moderate",2,1))'
                       f'*IF(F{r}="High",3,IF(F{r}="Moderate",2,1)))')
        ws[f"D{r}"] = f'=IF(G{r}="","",IF(G{r}>=6,"High",IF(G{r}>=3,"Moderate","Low")))'
        ws[f"D{r}"].font = BOLD_FONT
    if errors:
        raise SpecError("Threat values don't fit:\n  " + "\n  ".join(errors))
    add_list_validation(ws, LEVELS, f"E{first}:F{last}")
    add_list_validation(ws, DECISIONS, f"O{first}:O{last}")
    add_list_validation(ws, CONFIDENCE, f"T{first}:T{last}")
    rng = f"D{first}:D{last}"
    for text, fill, font in (("High", "FFFFC7CE", "FF9C0006"), ("Moderate", "FFFFEB9C", "FF9C5700"),
                             ("Low", "FFC6EFCE", "FF006100")):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'D{first}="{text}"'],
                                                       fill=PatternFill("solid", fgColor=fill),
                                                       font=Font(color=font, bold=True)))
    ws.conditional_formatting.add(f"T{first}:T{last}", FormulaRule(
        formula=[f'T{first}="To confirm"'], fill=PatternFill("solid", fgColor="FFFFEB9C")))
    ws.freeze_panes = f"D{first}"
    return first, last


def write_criteria(wb, threat_first, threat_last, footer_row):
    ws = wb.create_sheet("5. Risk Criteria")
    title_block(ws, "Risk criteria for the threat model",
                "Method: assets are tiered in '1. Assets'; threats are found with STRIDE, the OWASP Top 10 for LLM "
                "Applications (for AI agents and models) and a compliance check; each threat is scored on likelihood "
                "and impact as below (ISO 27005-style). Use the same criteria for every product so results can be compared.")
    for rng in ("A2:E2", "A3:E3"):
        ws.merge_cells(rng)
    ws.row_dimensions[2].height = 44
    for col, w in zip("ABCDE", (16, 44, 44, 44, 20)):
        ws.column_dimensions[col].width = w

    r = 5
    ws.cell(row=r, column=1, value="Likelihood: how likely is it within the next year?").font = Font(name=ARIAL, size=12, bold=True, color=NAVY)
    r += 1
    for i, h in enumerate(("Rating", "Meaning"), start=1):
        c = ws.cell(row=r, column=i, value=h)
        c.font, c.fill, c.border, c.alignment = HEADER_FONT, HEADER_FILL, BORDER, HEAD_ALIGN
    rows = [("Low", "Needs a skilled, targeted attacker and several controls to fail. Not seen against similar products recently."),
            ("Moderate", "A known technique with some controls in place. Could happen within about three years."),
            ("High", "An easy or common technique, or controls are weak or missing. Expected within a year.")]
    for name, text in rows:
        r += 1
        body_cell(ws, r, 1, name, bold=True)
        body_cell(ws, r, 2, text)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        ws.row_dimensions[r].height = 30

    r += 2
    ws.cell(row=r, column=1, value="Impact: use the asset's own rating").font = Font(name=ARIAL, size=12, bold=True, color=NAVY)
    r += 1
    c = ws.cell(row=r, column=1, value=("Impact is the Low / Moderate / High rating already given in '1. Assets' for the property the "
                                         "threat attacks: Confidentiality for leaks, Integrity for tampering, Availability for outages. "
                                         "Where a threat hits several assets, take the highest. The rating guide is under the asset list."))
    c.font, c.alignment = BODY_FONT, WRAP_TOP
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
    ws.row_dimensions[r].height = 44

    r += 2
    ws.cell(row=r, column=1, value="Risk matrix (likelihood x impact)").font = Font(name=ARIAL, size=12, bold=True, color=NAVY)
    r += 1
    for i, h in enumerate(("Likelihood / Impact", "Low (1)", "Moderate (2)", "High (3)"), start=1):
        c = ws.cell(row=r, column=i, value=h)
        c.font, c.fill, c.border, c.alignment = HEADER_FONT, HEADER_FILL, BORDER, HEAD_ALIGN
    fills = {"Low": "FFC6EFCE", "Moderate": "FFFFEB9C", "High": "FFFFC7CE"}
    for li, lname in ((3, "High (3)"), (2, "Moderate (2)"), (1, "Low (1)")):
        r += 1
        body_cell(ws, r, 1, lname, bold=True)
        for ii in (1, 2, 3):
            score = li * ii
            level = "High" if score >= 6 else "Moderate" if score >= 3 else "Low"
            cc = body_cell(ws, r, 1 + ii, f"{level} ({score})", center=True)
            cc.fill = PatternFill("solid", fgColor=fills[level])

    r += 2
    ws.cell(row=r, column=1, value="What each risk level means").font = Font(name=ARIAL, size=12, bold=True, color=NAVY)
    r += 1
    for i, h in enumerate(("Risk level", "Score", "Decision rule"), start=1):
        c = ws.cell(row=r, column=i, value=h)
        c.font, c.fill, c.border, c.alignment = HEADER_FONT, HEADER_FILL, BORDER, HEAD_ALIGN
    for lvl, sc, rule in (("High", "6 to 9", "Must be treated. Needs a named risk owner, a treatment and a target date."),
                          ("Moderate", "3 to 4", "Treat, or accept with the risk owner's written sign-off and a review date."),
                          ("Low", "1 to 2", "Accept and review at least once a year.")):
        r += 1
        body_cell(ws, r, 1, lvl, bold=True)
        body_cell(ws, r, 2, sc)
        body_cell(ws, r, 3, rule)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        ws.row_dimensions[r].height = 30

    r += 2
    ws.cell(row=r, column=1, value="Coverage").font = Font(name=ARIAL, size=12, bold=True, color=NAVY)
    rng = f"'4. Threat Model'!D{threat_first}:D{threat_last}"
    idr = f"'4. Threat Model'!A{threat_first}:A{threat_last}"
    lines = [("Threats listed", f"=COUNTA({idr})"),
             ("High risks", f'=COUNTIF({rng},"High")'),
             ("Moderate risks", f'=COUNTIF({rng},"Moderate")'),
             ("Low risks", f'=COUNTIF({rng},"Low")'),
             ("Treatment decision still 'To decide'",
              f"=COUNTIF('4. Threat Model'!O{threat_first}:O{threat_last},\"To decide\")"),
             ("Threats marked 'To confirm'",
              f"=COUNTIF('4. Threat Model'!T{threat_first}:T{threat_last},\"To confirm\")"),
             ("Critical assets (P3 + P4) in '1. Assets'", f"='1. Assets'!C{footer_row + 1}")]
    for label, formula in lines:
        r += 1
        body_cell(ws, r, 1, label, bold=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        body_cell(ws, r, 3, None, center=True)
        ws.cell(row=r, column=3).value = formula  # our own formula, not spec text


def write_questions(wb, questions):
    ws = wb.create_sheet("6. Open Questions")
    title_block(ws, "Open questions",
                "Anything the evidence could not settle. Nothing here was guessed into the other tabs: those cells are "
                "blank or marked 'To confirm' until the question is answered.")
    for rng in ("A2:H2", "A3:H3"):
        ws.merge_cells(rng)
    headers = ["#", "Question", "Why it matters", "Related items", "Who can answer", "Answer", "Answered by", "Date"]
    widths = [5, 48, 40, 18, 20, 40, 18, 12]
    style_header(ws, 4, headers, widths)
    total = len(questions) + 10
    for i in range(total):
        r = 5 + i
        q = questions[i] if i < len(questions) else {}
        vals = [i + 1 if q else None, q.get("question"), q.get("why"), q.get("related"), q.get("ask"),
                q.get("answer"), q.get("answered_by"), None]
        for col, v in enumerate(vals, start=1):
            body_cell(ws, r, col, as_text(v) if col != 1 else v, input_cell=col in (6, 7, 8), bold=col == 2)
        d = as_date(q.get("date"), f"open_questions[{i}].date") if q else None
        ws.cell(row=r, column=8, value=d).number_format = "yyyy-mm-dd"
    ws.freeze_panes = "C5"


def write_evidence(wb, evidence, run_date):
    ws = wb.create_sheet("7. Evidence Log")
    title_block(ws, "Evidence log",
                "Where each fact in this workbook came from. 'Verified in source' means it was read in a file, config "
                "or document; 'Stated by user' means a person said so; 'Inferred' means it was deduced and needs checking.")
    for rng in ("A2:F2", "A3:F3"):
        ws.merge_cells(rng)
    headers = ["#", "Applies to", "Fact", "Source (path, link or person)", "Basis", "Recorded on"]
    widths = [5, 20, 56, 44, 18, 12]
    style_header(ws, 4, headers, widths)
    errors = []
    for i, e in enumerate(evidence):
        r = 5 + i
        basis = as_text(e.get("basis"))
        if basis not in BASIS:
            errors.append(f"evidence[{i}]: basis must be one of {BASIS}")
        rec = as_date(e.get("recorded_on"), f"evidence[{i}].recorded_on") or run_date
        for col, v in enumerate([i + 1, e.get("item"), e.get("fact"), e.get("source"), basis, None], start=1):
            body_cell(ws, r, col, as_text(v) if col != 1 else v)
        ws.cell(row=r, column=6, value=rec).number_format = "yyyy-mm-dd"
    if errors:
        raise SpecError("Evidence entries don't fit:\n  " + "\n  ".join(errors))
    add_list_validation(ws, BASIS, f"E5:E{max(5, 4 + len(evidence) + 20)}")
    ws.freeze_panes = "C5"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("output")
    ap.add_argument("--template", default=str(DEFAULT_TEMPLATE))
    ap.add_argument("--overwrite", action="store_true",
                    help="replace an existing output file (by default the build refuses, so a team's edits are never lost)")
    args = ap.parse_args()

    if Path(args.output).exists() and not args.overwrite:
        print(f"OUTPUT EXISTS: {args.output} is already there. Write to a new name (add -2, -3) or pass --overwrite.",
              file=sys.stderr)
        sys.exit(3)
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    wb = load_workbook(args.template)
    try:
        check_template(wb)
        assets = spec.get("assets", [])
        if not assets:
            raise SpecError("The spec has no assets.")
        capacity = ASSET_LAST_ROW_TEMPLATE - ASSET_FIRST_ROW + 1
        last_row, footer_row = ASSET_LAST_ROW_TEMPLATE, ASSET_LAST_ROW_TEMPLATE + 1
        if len(assets) > capacity:
            last_row, footer_row = extend_asset_rows(wb, len(assets) - capacity)
        meta = spec.get("meta", {})
        run_date = as_date(meta.get("date"), "meta.date") or datetime.now()
        write_meta(wb, meta)
        write_assets(wb, assets, last_row)
        write_checklist(wb, spec.get("checklist", []))
        tf, tl = write_threats(wb, spec.get("threats", []), len(assets))
        write_criteria(wb, tf, tl, footer_row)
        write_questions(wb, spec.get("open_questions", []))
        write_evidence(wb, spec.get("evidence", []), run_date)
    except SpecError as e:
        print(f"SPEC ERROR: {e}", file=sys.stderr)
        sys.exit(2)
    wb.active = 0
    wb.save(args.output)
    for w in WARNINGS:
        print(f"WARNING: {w}", file=sys.stderr)
    print(json.dumps({"output": args.output, "assets": len(assets), "asset_rows_end": last_row,
                      "threats": len(spec.get("threats", [])), "open_questions": len(spec.get("open_questions", [])),
                      "evidence": len(spec.get("evidence", [])), "warnings": len(WARNINGS)}))


if __name__ == "__main__":
    main()
