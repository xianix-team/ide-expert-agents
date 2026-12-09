#!/usr/bin/env python3
"""Self-test for build_workbook.py and read_workbook.py. Needs Python 3 and openpyxl.

Usage:
    python selftest.py

Checks, in a temporary folder:
  1. A build fills the template and keeps its formulas.
  2. Spec text that starts with =, +, - or @ is stored as text, never as a live formula.
  3. The build refuses to overwrite an existing file unless --overwrite is passed.
  4. build -> read -> build keeps every field.
  5. Clearing an asset row and reading the workbook back remaps the asset numbers in threats,
     open questions and evidence, and warns about references to the removed asset.
  6. More than 40 assets extend the template's rows, totals and summary references.
  7. Renumbering leaves checklist IDs (3.4) alone and warns about bare numbers not written as "Asset N".
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
BUILD, READ = HERE / "build_workbook.py", HERE / "read_workbook.py"
LEVELS = ["Low", "Moderate", "High"]


def asset(n):
    return {"name": f"Asset {n} name", "type": "Data", "description": "Test asset",
            "classification": "Confidential", "personal_data": "No", "client_env_access": "None",
            "confidentiality": LEVELS[n % 3], "integrity": LEVELS[(n + 1) % 3], "availability": "Low",
            "contract_min_tier": "None", "rating_rationale": "Test", "sources": [f"repo-a: file{n}.md"]}


def spec(n_assets):
    return {
        "meta": {"project_name": "Self-test product", "team_lead": "Team / lead", "filled_by": "selftest",
                 "date": "2026-01-01"},
        "assets": [asset(i) for i in range(1, n_assets + 1)],
        "checklist": [{"id": "3.4", "status": "Yes", "answer": "=1+1", "evidence": "@SUM(A1)"}],
        "threats": [{"id": "T01", "system": "API", "threat": "Test threat", "likelihood": "High", "impact": "High",
                     "assets": "2, 3", "scenario": '=HYPERLINK("http://example.invalid","click")',
                     "confidence": "Inferred"},
                    {"id": "T02", "system": "API", "threat": "Only asset 1", "likelihood": "Low", "impact": "Low",
                     "assets": "1", "confidence": "To confirm"}],
        "open_questions": [{"question": "Who owns it?", "related": "Asset 4", "ask": "Team lead"}],
        "evidence": [{"item": "Assets 1, 3", "fact": "-starts with a minus", "source": "+plus",
                      "basis": "Verified in source"}],
    }


def run(script, *args, expect=0):
    p = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True)
    assert p.returncode == expect, f"{script.name} {args}: exit {p.returncode}\n{p.stdout}\n{p.stderr}"
    return p


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        s = tmp / "s.json"
        s.write_text(json.dumps(spec(5)))
        out = tmp / "w.xlsx"

        # 1 and 2
        run(BUILD, s, out)
        wb = load_workbook(out)
        a, tm, ev, ck = wb["1. Assets"], wb["4. Threat Model"], wb["7. Evidence Log"], wb["2. Checklist"]
        assert a["S7"].data_type == "f", "template tier formula lost"
        assert tm["D5"].data_type == "f" and tm["G5"].data_type == "f", "risk formulas missing"
        for cell, want in ((tm["J5"], '=HYPERLINK("http://example.invalid","click")'), (ev["C5"], "-starts with a minus"),
                           (ev["D5"], "+plus")):
            assert cell.data_type != "f" and cell.value == want, f"{cell.coordinate} became a formula or changed"
        row = next(r for r in range(2, ck.max_row + 1) if str(ck[f"A{r}"].value) == "3.4")
        assert ck[f"H{row}"].data_type != "f" and ck[f"I{row}"].data_type != "f", "checklist text became a formula"
        print("ok  build keeps template formulas and stores formula-like text as text")

        # 3
        p = run(BUILD, s, out, expect=3)
        assert "OUTPUT EXISTS" in p.stderr
        run(BUILD, s, out, "--overwrite")
        print("ok  existing output is refused unless --overwrite")

        # 4
        rt, out2 = tmp / "rt.json", tmp / "w2.xlsx"
        run(READ, out, rt)
        run(BUILD, rt, out2)
        rt2 = tmp / "rt2.json"
        run(READ, out2, rt2)
        assert json.loads(rt.read_text()) == json.loads(rt2.read_text()), "round trip changed the spec"
        print("ok  build -> read -> build keeps every field")

        # 5: a person clears asset #1 in Excel
        wb = load_workbook(out)
        ws = wb["1. Assets"]
        for col in "BCDEFGHIJKLMNOPQRTV":
            ws[f"{col}7"].value = None
        ws["B7"].comment = None
        wb.save(out)
        p = run(READ, out, rt)
        got = json.loads(rt.read_text())
        assert [x["name"] for x in got["assets"]][:2] == ["Asset 2 name", "Asset 3 name"]
        t01 = next(t for t in got["threats"] if t["id"] == "T01")
        t02 = next(t for t in got["threats"] if t["id"] == "T02")
        assert t01["assets"] == "1, 2", f"T01 not remapped: {t01['assets']}"
        assert "assets" not in t02, "T02 still points at the removed asset"
        assert got["open_questions"][0]["related"] == "Asset 3", got["open_questions"][0]["related"]
        assert got["evidence"][0]["item"] == "Assets 1 (removed), 2", got["evidence"][0]["item"]
        assert "T02" in p.stderr and "no longer exists" in p.stderr, "no warning for the removed asset"
        print("ok  clearing an asset row remaps threats, questions and evidence, and warns")

        # 6
        s.write_text(json.dumps(spec(45)))
        out3 = tmp / "w45.xlsx"
        info = json.loads(run(BUILD, s, out3).stdout)
        assert info["asset_rows_end"] == 51
        wb = load_workbook(out3)
        a = wb["1. Assets"]
        assert a["S51"].data_type == "f" and a["B52"].value == "Total assets listed"
        assert a["C52"].value == "=COUNTA(B7:B51)", a["C52"].value
        assert wb["3. Summary"]["B15"].value == "='1. Assets'!C52"
        print("ok  more than 40 assets extend rows, totals and summary references")

    # 7: free-text references next to checklist IDs and bare numbers
    sys.path.insert(0, str(HERE))
    from read_workbook import remap_asset_numbers
    refs = ["Asset 2, 3.4", "Assets 2, 13.4", "Asset 2. Checklist 3.4", "Assets 2 and 4, T01", "2, T01"]
    s7 = {"threats": [], "evidence": [], "open_questions": [{"related": r} for r in refs]}
    warns = remap_asset_numbers(s7, {2: 1, 3: 2, 4: 3})
    got = [q["related"] for q in s7["open_questions"]]
    assert got == ["Asset 1, 3.4", "Assets 1, 13.4", "Asset 1. Checklist 3.4", "Assets 1 and 3, T01", "2, T01"], got
    assert len(warns) == 1 and "open question 5" in warns[0], warns
    print("ok  checklist IDs next to asset references are kept, and bare numbers are warned about")
    print("selftest passed")


if __name__ == "__main__":
    main()
