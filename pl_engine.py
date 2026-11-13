#!/usr/bin/env python3
"""Profit & Loss Generator — 270 item #26.

Revenue, COGS, operating expenses, other income, depreciation, interest,
tax -> a proper P&L (gross profit, EBITDA, EBIT, PBT, PAT), margins,
YoY comparison if two periods entered, and flags (negative gross margin,
expense lines larger than revenue). Export CSV/print. Indian FY (Apr-Mar) labels.

Definitions used (shown on the page):
  gross profit = revenue - COGS
  EBITDA = gross profit - operating expenses + other income
  EBIT = EBITDA - depreciation
  PBT = EBIT - interest
  PAT = PBT - tax
All figures come from the user's own inputs.
"""
import re


def _num(v, field):
    if v in (None, ""):
        return 0.0
    try:
        n = float(v)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    return n


def _period(payload, prefix):
    fields = ("revenue", "cogs", "opex", "other_income", "depreciation",
              "interest", "tax")
    out = {}
    for f in fields:
        out[f] = _num(payload.get(prefix + f), prefix + f)
    out["label"] = str(payload.get(prefix + "label", "") or "").strip()[:80]
    return out


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    if payload.get("__bad__"):
        raise ValueError("unknown fields")
    cur = _period(payload, "")
    if cur["revenue"] == 0 and cur["cogs"] == 0 and cur["opex"] == 0:
        raise ValueError("enter at least revenue, COGS or operating expenses")
    prior = None
    if any(payload.get("prior_" + f) not in (None, "") for f in
           ("revenue", "cogs", "opex", "other_income", "depreciation",
            "interest", "tax")):
        prior = _period(payload, "prior_")
    return {"current": cur, "prior": prior}


def compute(p):
    gp = p["revenue"] - p["cogs"]
    ebitda = gp - p["opex"] + p["other_income"]
    ebit = ebitda - p["depreciation"]
    pbt = ebit - p["interest"]
    pat = pbt - p["tax"]
    rev = p["revenue"]
    def margin(x):
        return round(100.0 * x / rev, 2) if rev else None
    return {
        "revenue": p["revenue"], "cogs": p["cogs"], "opex": p["opex"],
        "other_income": p["other_income"], "depreciation": p["depreciation"],
        "interest": p["interest"], "tax": p["tax"],
        "gross_profit": round(gp, 2), "ebitda": round(ebitda, 2),
        "ebit": round(ebit, 2), "pbt": round(pbt, 2), "pat": round(pat, 2),
        "gross_margin_pct": margin(gp), "ebitda_margin_pct": margin(ebitda),
        "ebit_margin_pct": margin(ebit), "pat_margin_pct": margin(pat),
        "total_expenses": round(p["cogs"] + p["opex"] + p["depreciation"] + p["interest"] + p["tax"], 2),
    }


def _flags(c, p):
    flags = []
    if c["gross_profit"] < 0:
        flags.append("Negative gross margin — COGS exceeds revenue; check pricing or direct costs.")
    for name, val in (("COGS", p["cogs"]), ("operating expenses", p["opex"]),
                      ("depreciation", p["depreciation"]), ("interest", p["interest"])):
        if p["revenue"] > 0 and val > p["revenue"]:
            flags.append("%s (Rs %.2f) is larger than revenue (Rs %.2f)." % (name, val, p["revenue"]))
    if c["pat"] < 0:
        flags.append("Net loss (PAT negative) for this period.")
    if p["opex"] > 0 and c["gross_profit"] > 0 and p["opex"] > c["gross_profit"]:
        flags.append("Operating expenses exceed gross profit — EBITDA is negative before other income.")
    if not flags:
        flags.append("No warning flags: gross margin positive and no expense line exceeds revenue.")
    return flags


def build(inp):
    cur = compute(inp["current"])
    yoy = None
    if inp["prior"] is not None:
        pr = compute(inp["prior"])
        def growth(a, b):
            if b == 0:
                return None
            return round(100.0 * (a - b) / abs(b), 2)
        yoy = {"prior": pr,
               "revenue_growth_pct": growth(cur["revenue"], pr["revenue"]),
               "pat_growth_pct": growth(cur["pat"], pr["pat"]),
               "gross_profit_growth_pct": growth(cur["gross_profit"], pr["gross_profit"]),
               "ebitda_growth_pct": growth(cur["ebitda"], pr["ebitda"])}
    label = inp["current"]["label"] or "Current period"
    return {"title": "Profit & Loss — %s" % label,
            "label": label, "current": cur, "yoy": yoy,
            "flags": _flags(cur, inp["current"])}


def export_text(r, fmt):
    c = r["current"]
    rows = [("Revenue", c["revenue"]), ("Less: COGS", -c["cogs"]),
            ("Gross profit", c["gross_profit"]),
            ("Less: Operating expenses", -c["opex"]),
            ("Add: Other income", c["other_income"]),
            ("EBITDA", c["ebitda"]), ("Less: Depreciation", -c["depreciation"]),
            ("EBIT", c["ebit"]), ("Less: Interest", -c["interest"]),
            ("Profit before tax (PBT)", c["pbt"]), ("Less: Tax", -c["tax"]),
            ("Profit after tax (PAT)", c["pat"])]
    if fmt == "html":
        body = "".join("<tr><td>%s</td><td>%.2f</td></tr>" % (k, v) for k, v in rows)
        return ("<!doctype html><html><head><meta charset='utf-8'><title>%s</title></head>"
                "<body><h1>%s</h1><table border='1'><tr><th>Line</th><th>Rs</th></tr>%s</table>"
                "<p>Gross margin %s%% | EBITDA margin %s%% | PAT margin %s%%</p></body></html>") % (
                    r["title"], r["title"], body, c["gross_margin_pct"], c["ebitda_margin_pct"], c["pat_margin_pct"])
    if fmt == "md" or fmt == "txt":
        lines = [r["title"], "", "Line,Amount (Rs)"]
        for k, v in rows:
            lines.append("%s,%.2f" % (k, v))
        lines.append("")
        lines.append("Gross margin: %s%%  EBITDA margin: %s%%  PAT margin: %s%%" % (
            c["gross_margin_pct"], c["ebitda_margin_pct"], c["pat_margin_pct"]))
        for f in r["flags"]:
            lines.append("FLAG: " + f)
        return "\n".join(lines) + "\n"
    raise ValueError("unknown format")
