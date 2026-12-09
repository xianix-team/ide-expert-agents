#!/usr/bin/env python3
"""Read a workbook made by build_workbook.py (and possibly edited by people since) back into spec JSON.

Usage:
    python read_workbook.py existing.xlsx spec.json

Use this before updating a workbook a team has already worked on, so their edits
(owners, ratings, answers, decisions) are kept when the workbook is rebuilt.
Only input cells are read; calculated cells (Tier, Next step, Risk level, scores) are rebuilt by the template.

Assets are renumbered 1, 2, 3... in the order they are read, because the rebuild numbers them that way.
When a person has cleared, moved or added asset rows, the references to asset numbers in the threats
("assets"), open questions ("related") and evidence log ("item") are remapped to the new numbers.
A reference to an asset that no longer exists is reported as a warning: it is dropped from a threat's
asset list, and marked "(removed)" in free-text references, so a person can review it.
"""
import json
import re
import sys
from datetime import date, datetime

from openpyxl import load_workbook

ASSET_KEYS = {
    "B": "name", "C": "type", "D": "description", "E": "data_held", "F": "classification",
    "G": "personal_data", "H": "owner", "I": "custodian", "J": "primary_users", "K": "location",
    "L": "iso_ref", "M": "can_access", "N": "client_env_access", "O": "confidentiality",
    "P": "integrity", "Q": "availability", "R": "contract_min_tier", "T": "rating_rationale",
    "V": "last_reviewed",
}
THREAT_KEYS = ["id", "system", "threat", None, "likelihood", "impact", None, "assets", "category", "scenario",
               "controls_live", "controls_planned", "gaps", "treatment", "decision", "risk_owner", "target_date",
               "annex_a", "evidence", "confidence"]


def clean(v):
    if isinstance(v, (datetime, date)):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, str):
        return v.strip() or None
    return v


# "Asset 4", "Assets 1, 3 and 7". A number followed by ".<digit>" is a checklist ID such as 3.4, not an asset.
_NUM = r"\d+(?!\d|\.\d)"
ASSET_REF = re.compile(rf"\b(Assets?\s*#?\s*)({_NUM}(?:\s*(?:,|and|&)\s*#?{_NUM})*)", re.IGNORECASE)
# A number left over once the Asset references are taken out, that isn't part of an ID like T01 or 3.4.
BARE_NUMBER = re.compile(r"(?<![\w.])\d+(?!\w|\.\d)")


def remap_asset_numbers(spec, renumber):
    """Point asset references at the numbers the rebuild will give. Returns warnings."""
    warnings = []
    if all(o == n for o, n in renumber.items()):
        return warnings

    for t in spec["threats"]:
        refs = t.get("assets")
        if not refs:
            continue
        kept, dropped = [], []
        for n in re.findall(r"\d+", str(refs)):
            (kept if int(n) in renumber else dropped).append(int(n))
        if dropped:
            warnings.append(f"threat {t.get('id')}: asset #{', #'.join(map(str, dropped))} no longer exists "
                            f"and was removed from its asset list. Review this threat.")
        t["assets"] = ", ".join(str(renumber[n]) for n in kept)
        if not t["assets"]:
            del t["assets"]

    def fix_text(text, where):
        def swap(m):
            parts = re.split(r"(\d+)", m.group(2))
            out = []
            for p in parts:
                if p.isdigit():
                    n = int(p)
                    if n in renumber:
                        out.append(str(renumber[n]))
                    else:
                        out.append(f"{n} (removed)")
                        warnings.append(f"{where}: refers to asset #{n}, which no longer exists. Review it.")
                else:
                    out.append(p)
            return m.group(1) + "".join(out)
        if BARE_NUMBER.search(ASSET_REF.sub("", text)):
            warnings.append(f"{where}: '{text}' has a number not written as 'Asset N', so it was not renumbered. "
                            f"Check whether it refers to an asset.")
        return ASSET_REF.sub(swap, text)

    for i, q in enumerate(spec["open_questions"]):
        if isinstance(q.get("related"), str):
            q["related"] = fix_text(q["related"], f"open question {i + 1}")
    for i, e in enumerate(spec["evidence"]):
        if isinstance(e.get("item"), str):
            e["item"] = fix_text(e["item"], f"evidence {i + 1}")
    return warnings


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    wb = load_workbook(sys.argv[1])
    spec = {"meta": {}, "assets": [], "checklist": [], "threats": [], "open_questions": [], "evidence": []}

    hu = wb["How to Use"]
    for row, key in ((16, "project_name"), (17, "team_lead"), (18, "filled_by"), (19, "date")):
        spec["meta"][key] = clean(hu[f"C{row}"].value)

    ws = wb["1. Assets"]
    renumber = {}  # number shown in column A -> number after rebuild
    r = 7
    while ws[f"B{r}"].value != "Total assets listed" and r < 2000:
        if ws[f"B{r}"].value not in (None, ""):
            old_no = ws[f"A{r}"].value
            if isinstance(old_no, (int, float)) or (isinstance(old_no, str) and old_no.strip().isdigit()):
                renumber[int(old_no)] = len(spec["assets"]) + 1
            a = {k: clean(ws[f"{c}{r}"].value) for c, k in ASSET_KEYS.items()}
            note = ws[f"B{r}"].comment.text if ws[f"B{r}"].comment else ""
            for line in note.splitlines():
                if line.startswith("Sources: "):
                    a["sources"] = [s.strip() for s in line[9:].split(";") if s.strip()]
                if line.startswith("To confirm: "):
                    a["to_confirm"] = [s.strip() for s in line[12:].split(";") if s.strip()]
            spec["assets"].append({k: v for k, v in a.items() if v not in (None, "")})
        r += 1

    ck = wb["2. Checklist"]
    for r in range(2, ck.max_row + 1):
        if ck[f"F{r}"].value and any(ck[f"{c}{r}"].value not in (None, "") for c in "GHIJK"):
            spec["checklist"].append({k: v for k, v in {
                "id": str(ck[f"A{r}"].value), "status": clean(ck[f"G{r}"].value), "answer": clean(ck[f"H{r}"].value),
                "evidence": clean(ck[f"I{r}"].value), "owner": clean(ck[f"J{r}"].value),
                "target_date": clean(ck[f"K{r}"].value)}.items() if v not in (None, "")})

    if "4. Threat Model" in wb.sheetnames:
        tm = wb["4. Threat Model"]
        for r in range(5, tm.max_row + 1):
            if tm[f"C{r}"].value in (None, ""):
                continue
            t = {k: clean(tm.cell(row=r, column=i + 1).value) for i, k in enumerate(THREAT_KEYS) if k}
            spec["threats"].append({k: v for k, v in t.items() if v not in (None, "")})

    if "6. Open Questions" in wb.sheetnames:
        oq = wb["6. Open Questions"]
        for r in range(5, oq.max_row + 1):
            if oq[f"B{r}"].value in (None, ""):
                continue
            q = {"question": clean(oq[f"B{r}"].value), "why": clean(oq[f"C{r}"].value),
                 "related": clean(oq[f"D{r}"].value), "ask": clean(oq[f"E{r}"].value),
                 "answer": clean(oq[f"F{r}"].value), "answered_by": clean(oq[f"G{r}"].value),
                 "date": clean(oq[f"H{r}"].value)}
            spec["open_questions"].append({k: v for k, v in q.items() if v not in (None, "")})

    if "7. Evidence Log" in wb.sheetnames:
        ev = wb["7. Evidence Log"]
        for r in range(5, ev.max_row + 1):
            if ev[f"C{r}"].value in (None, ""):
                continue
            spec["evidence"].append({k: v for k, v in {
                "item": clean(ev[f"B{r}"].value), "fact": clean(ev[f"C{r}"].value),
                "source": clean(ev[f"D{r}"].value), "basis": clean(ev[f"E{r}"].value),
                "recorded_on": clean(ev[f"F{r}"].value)}.items() if v not in (None, "")})

    warnings = remap_asset_numbers(spec, renumber)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)

    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)
    summary = {k: len(v) for k, v in spec.items() if isinstance(v, list)}
    summary["renumbered_assets"] = sum(1 for o, n in renumber.items() if o != n)
    summary["warnings"] = len(warnings)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
