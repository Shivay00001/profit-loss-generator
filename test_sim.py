#!/usr/bin/env python3
"""Sim tests for profit-loss-generator (no server, no LLM)."""
import sys
import pl_engine as E

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    inp = {"revenue": 1000000, "cogs": 600000, "opex": 250000, "other_income": 10000,
           "depreciation": 30000, "interest": 20000, "tax": 27000, "label": "FY 2025-26"}
    r = E.build(E.parse_inputs(inp))
    c = r["current"]
    check("gross profit 400000", c["gross_profit"] == 400000.0, str(c["gross_profit"]))
    check("ebitda 160000", c["ebitda"] == 160000.0, str(c["ebitda"]))
    check("ebit 130000", c["ebit"] == 130000.0, str(c["ebit"]))
    check("pbt 110000", c["pbt"] == 110000.0, str(c["pbt"]))
    check("pat 83000", c["pat"] == 83000.0, str(c["pat"]))
    check("gross margin 40%", c["gross_margin_pct"] == 40.0, str(c["gross_margin_pct"]))
    check("ebitda margin 16%", c["ebitda_margin_pct"] == 16.0)
    check("pat margin 8.3%", c["pat_margin_pct"] == 8.3, str(c["pat_margin_pct"]))
    check("no warning flags", "No warning flags" in r["flags"][0], str(r["flags"]))
    # YoY
    inp2 = dict(inp, prior_revenue=800000, prior_cogs=500000, prior_opex=220000,
                prior_other_income=5000, prior_depreciation=25000,
                prior_interest=15000, prior_tax=13500, prior_label="FY 2024-25")
    r2 = E.build(E.parse_inputs(inp2))
    check("yoy revenue +25%", r2["yoy"]["revenue_growth_pct"] == 25.0, str(r2["yoy"]))
    check("yoy prior pat 31500", r2["yoy"]["prior"]["pat"] == 31500.0, str(r2["yoy"]["prior"]["pat"]))
    check("yoy pat +163.49%", r2["yoy"]["pat_growth_pct"] == 163.49, str(r2["yoy"]["pat_growth_pct"]))
    # negative gross margin flag
    r3 = E.build(E.parse_inputs({"revenue": 100000, "cogs": 150000, "opex": 10000}))
    check("neg gross margin flagged", any("Negative gross margin" in f for f in r3["flags"]))
    check("neg gross profit -50000", r3["current"]["gross_profit"] == -50000.0)
    # expense > revenue flag
    r4 = E.build(E.parse_inputs({"revenue": 100000, "cogs": 10000, "opex": 150000}))
    check("opex > revenue flagged", any("operating expenses" in f and "larger than revenue" in f for f in r4["flags"]))
    check("net loss flagged", any("Net loss" in f for f in r4["flags"]))
    # validation
    try:
        E.parse_inputs({})
        check("empty input rejected", False)
    except ValueError:
        check("empty input rejected", True)
    try:
        E.parse_inputs({"revenue": "abc"})
        check("non-numeric rejected", False)
    except ValueError:
        check("non-numeric rejected", True)
    check("export csv has PAT", "Profit after tax (PAT),83000.00" in E.export_text(r, "md"))
    check("export html has table", "<table" in E.export_text(r, "html"))
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
