import pytest

from financial_engine import scenarios as sc

BASE = {"revenue": 1000, "cogs": 600, "operating_expenses": 200, "operating_income": 200, "interest_expense": 20,
        "net_income": 135, "cash": 100, "current_assets": 400, "current_liabilities": 200,
        "total_liabilities": 500, "equity": 500}


def run(**kw):
    return sc.project(BASE, sc.Assumptions(deduction_rate=0.25, **kw), 1)[0]


def test_revenue_drop():
    r = run(revenue_growth=-0.15)
    assert (r["revenue"], r["net_income"], r["cash"]) == pytest.approx((850, 90, 190))


def test_new_debt():
    r = run(new_debt=100, interest_rate=0.10)
    assert (r["net_income"], r["cash"], r["debt_to_equity"]) == pytest.approx((127.5, 327.5, 600 / 627.5))


def test_investment_can_exhaust_cash():
    assert run(investment=300)["cash"] == pytest.approx(-65)


def test_rate_and_missing_data():
    assert sc.implied_deduction_rate(BASE) == pytest.approx(0.25)
    r = sc.project({k: BASE[k] for k in sc.REQUIRED}, sc.Assumptions(), 1)[0]
    assert r["cash"] is None and r["current_ratio"] is None
    with pytest.raises(ValueError):
        sc.project({"revenue": 10}, sc.Assumptions())


def test_scenario_order():
    s = sc.scenarios(BASE, sc.Assumptions(), 0.05)
    assert s["Optimistic"][-1]["net_income"] > s["Realistic"][-1]["net_income"] > s["Pessimistic"][-1]["net_income"]
