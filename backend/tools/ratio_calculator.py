def safe_div(a, b, default=None):
    try:
        return round(a / b, 2) if b and b != 0 else default
    except (TypeError, ZeroDivisionError):
        return default


def compute_ratios(fin: dict) -> dict:
    bs = fin.get("balance_sheet", {})
    inc = fin.get("income_statement", {})
    cf = fin.get("cash_flow", {})

    current_assets = bs.get("current_assets", 0)
    inventory = bs.get("inventory", 0)
    current_liabilities = bs.get("current_liabilities", 0)
    total_liabilities = bs.get("total_liabilities", 0)
    total_equity = bs.get("total_equity", 0)
    total_assets = bs.get("total_assets", 0)
    long_term_debt = bs.get("long_term_debt", 0)
    short_term_debt = bs.get("short_term_debt", 0)
    total_debt = long_term_debt + short_term_debt

    revenue = inc.get("revenue", 0)
    ebit = inc.get("ebit", 0)
    interest_expense = inc.get("interest_expense", 0)
    net_income = inc.get("net_income", 0)

    operating_cf = cf.get("operating_cash_flow", 0)
    capex = cf.get("capex", 0)
    free_cash_flow = cf.get("free_cash_flow", operating_cf - abs(capex))

    ratios = {
        "current_ratio": safe_div(current_assets, current_liabilities),
        "quick_ratio": safe_div(current_assets - inventory, current_liabilities),
        "debt_to_equity": safe_div(total_liabilities, total_equity),
        "debt_to_assets": safe_div(total_liabilities, total_assets),
        "interest_coverage": safe_div(ebit, interest_expense),
        "net_profit_margin_pct": safe_div(net_income * 100, revenue),
        "return_on_equity_pct": safe_div(net_income * 100, total_equity),
        "operating_cf_ratio": safe_div(operating_cf, current_liabilities),
        "free_cash_flow_millions": round(free_cash_flow, 1) if free_cash_flow is not None else None,
        "leverage_ratio": safe_div(total_assets, total_equity),
        "total_debt_millions": round(total_debt, 1),
    }
    return {k: v for k, v in ratios.items() if v is not None}


def flag_ratio_anomalies(ratios: dict, profile: str = "", sector: str = "") -> list[dict]:
    """Return list of {metric, value, severity, note} for concerning ratios."""
    flags = []
    is_bank = sector == "banking"

    cr = ratios.get("current_ratio")
    if cr is not None and not is_bank:  # current_ratio is not meaningful for banks
        if cr < 1.0:
            flags.append({"metric": "current_ratio", "value": cr, "severity": "critical",
                          "note": f"Current ratio {cr} < 1.0 — liabilities exceed short-term assets"})
        elif cr < 1.3:
            flags.append({"metric": "current_ratio", "value": cr, "severity": "warn",
                          "note": f"Current ratio {cr} is thin"})

    ic = ratios.get("interest_coverage")
    if ic is not None:
        if ic < 1.5:
            flags.append({"metric": "interest_coverage", "value": ic, "severity": "critical",
                          "note": f"Interest coverage {ic}x — earnings barely cover interest"})
        elif ic < 3.0:
            flags.append({"metric": "interest_coverage", "value": ic, "severity": "warn",
                          "note": f"Interest coverage {ic}x is low"})

    dte = ratios.get("debt_to_equity")
    if dte is not None and not is_bank:  # banks are always highly levered by design
        if dte > 5.0 or dte < 0:
            flags.append({"metric": "debt_to_equity", "value": dte, "severity": "critical",
                          "note": f"Debt/equity {dte} — highly leveraged or negative equity"})
        elif dte > 2.5:
            flags.append({"metric": "debt_to_equity", "value": dte, "severity": "warn",
                          "note": f"Debt/equity {dte} is elevated"})

    npm = ratios.get("net_profit_margin_pct")
    if npm is not None and npm < 0:
        flags.append({"metric": "net_profit_margin_pct", "value": npm, "severity": "critical",
                      "note": f"Negative net margin {npm}% — company is losing money"})

    fcf = ratios.get("free_cash_flow_millions")
    if fcf is not None and fcf < 0:
        flags.append({"metric": "free_cash_flow_millions", "value": fcf, "severity": "warn",
                      "note": f"Negative free cash flow ${fcf}M"})

    return flags
