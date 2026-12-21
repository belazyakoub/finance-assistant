"""Deterministic forecasting / what-if model. No AI imports.

Simplifications (shown to the user): COGS keeps its share of revenue; net profit is retained; new debt is
long-term and drawn in year 1; investment is paid from cash in year 1 with no return; no working-capital
or depreciation effects. Missing figures stay None, never 0.
"""
from dataclasses import dataclass, replace
from typing import Dict, List, Optional

from financial_engine.common import safe_div

REQUIRED = ("revenue", "cogs", "operating_expenses")


@dataclass(frozen=True)
class Assumptions:
    revenue_growth: float = 0.0   # fractions: 0.10 = +10%
    opex_growth: float = 0.0
    new_debt: float = 0.0
    interest_rate: float = 0.0
    investment: float = 0.0
    deduction_rate: float = 0.0   # tax and other deductions below operating profit


def missing_inputs(base: Dict[str, float]) -> List[str]:
    missing = [k for k in REQUIRED if k not in base]
    if base.get("revenue") == 0:
        missing.append("revenue")
    return missing


def implied_deduction_rate(base: Dict[str, float]) -> Optional[float]:
    """Share of (operating profit - interest) lost before net profit, if it can be derived."""
    if missing_inputs(base) or "net_income" not in base:
        return None
    oi = base.get("operating_income", base["revenue"] - base["cogs"] - base["operating_expenses"])
    pretax = oi - base.get("interest_expense", 0.0)  # unreported interest is absorbed by the rate
    if pretax <= 0:
        return None
    rate = 1 - base["net_income"] / pretax
    return rate if 0 <= rate < 1 else None


def project(base: Dict[str, float], a: Assumptions, years: int = 3) -> List[Dict[str, Optional[float]]]:
    if missing_inputs(base):
        raise ValueError("Missing inputs: " + ", ".join(missing_inputs(base)))
    revenue, opex = base["revenue"], base["operating_expenses"]
    cogs_share = base["cogs"] / base["revenue"]
    gap = revenue - base["cogs"] - opex
    other = base.get("operating_income", gap) - gap
    bs = {k: base.get(k) for k in ("cash", "current_assets", "total_liabilities", "equity")}
    current_liabilities = base.get("current_liabilities")

    def add(key, amount):
        if bs[key] is not None:
            bs[key] += amount

    rows = []
    for year in range(1, years + 1):
        revenue *= 1 + a.revenue_growth
        opex *= 1 + a.opex_growth
        cogs = revenue * cogs_share
        operating = revenue - cogs - opex + other
        pretax = operating - base.get("interest_expense", 0.0) - a.new_debt * a.interest_rate
        net = pretax - max(pretax, 0.0) * a.deduction_rate
        debt = a.new_debt if year == 1 else 0.0
        invest = a.investment if year == 1 else 0.0
        add("cash", net + debt - invest)
        add("current_assets", net + debt - invest)
        add("total_liabilities", debt)
        add("equity", net)
        equity = bs["equity"]
        rows.append({
            "year": year, "revenue": revenue, "expenses": revenue - net, "operating_income": operating,
            "net_income": net, "net_margin": safe_div(net, revenue), "cash": bs["cash"],
            "current_ratio": safe_div(bs["current_assets"], current_liabilities),
            "debt_to_equity": safe_div(bs["total_liabilities"], equity) if equity and equity > 0 else None,
        })
    return rows


def scenarios(base, a: Assumptions, spread: float, years: int = 3) -> dict:
    def shifted(sign):
        return replace(a, revenue_growth=a.revenue_growth + sign * spread, opex_growth=a.opex_growth - sign * spread)
    return {name: project(base, shifted(s), years)
            for name, s in (("Optimistic", 1), ("Realistic", 0), ("Pessimistic", -1))}
