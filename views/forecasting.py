import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from financial_engine import scenarios as sc
from financial_engine.models import FIELD_LABELS
from ui import components as ui, state

ui.page_header("Forecast & What-if", "Change the assumptions and see the effect. Forecasts are not results.")
ds = state.dataset()
if ds is None:
    st.info("No confirmed figures yet. Upload and confirm a document, or load the demonstration data.")
    if st.button("Load demonstration data"):
        state.load_demo()
        st.rerun()
    st.stop()
ui.status_bar(ds)
period = st.selectbox("Base period", ds.labels[::-1])
base = ds.values(period)
if sc.missing_inputs(base):
    st.warning("Cannot forecast. Missing or zero: " + ", ".join(FIELD_LABELS[k] for k in sc.missing_inputs(base)))
    st.stop()

previous = ds.previous(period) or {}
trend = base["revenue"] / previous["revenue"] - 1 if previous.get("revenue", 0) > 0 else 0.0
rate = sc.implied_deduction_rate(base)
k = f"fc_{id(ds)}_{period}_"   # new data or period resets the controls
c1, c2, c3 = st.columns(3)
growth = c1.slider("Revenue growth per year (%)", -50, 50, max(-50, min(50, round(trend * 100))), key=k + "g")
opex = c2.slider("Operating expense growth (%)", -50, 50, 0, key=k + "o")
spread = c3.slider("Scenario spread (± points)", 0, 25, 5, key=k + "s")
debt = c1.number_input("Additional debt", 0.0, key=k + "d")
interest = c2.number_input("Interest rate on new debt (%)", 0.0, 100.0, 7.0, key=k + "i")
invest = c3.number_input("Additional investment", 0.0, key=k + "v")
deduct = c1.number_input("Tax and other deductions (%)", 0.0, 99.0, round((rate or 0) * 100, 1), key=k + "t")
years = c2.slider("Years", 1, 5, 3, key=k + "y")
if rate is None:
    st.warning("The deduction rate could not be derived from this period. Enter it yourself; at 0% profit is pre-tax.")

a = sc.Assumptions(growth / 100, opex / 100, debt, interest / 100, invest, deduct / 100)
results = sc.scenarios(base, a, spread / 100, years)
unchanged = sc.project(base, sc.Assumptions(deduction_rate=deduct / 100), years)

METRICS = {"Revenue": "revenue", "Expenses": "expenses", "Net profit": "net_income",
           "Cash (simplified)": "cash", "Current ratio": "current_ratio", "Debt-to-equity": "debt_to_equity"}
st.subheader("Effect in year 1, compared with no change")
cols = st.columns(3)
for i, (label, key) in enumerate(METRICS.items()):
    new, old = results["Realistic"][0][key], unchanged[0][key]
    fmt = "{:,.2f}" if key in ("current_ratio", "debt_to_equity") else "{:,.0f}"
    cols[i % 3].metric(label, "n/a" if new is None else fmt.format(new),
                       None if new is None or old is None else fmt.format(new - old),
                       delta_color="inverse" if key in ("expenses", "debt_to_equity") else "normal")

choice = st.selectbox("Chart", list(METRICS))
key = METRICS[choice]
fig = go.Figure()
history = ds.labels[: ds.labels.index(period) + 1]
if key in ("revenue", "net_income", "cash"):
    fig.add_scatter(x=history, y=[ds.values(p).get(key) for p in history], name="Actual", line={"color": "#376B91", "width": 3})
x = [f"Forecast +{n}" for n in range(1, years + 1)]
for name, color in (("Optimistic", "#71864A"), ("Realistic", "#7CA6C9"), ("Pessimistic", "#B7791F")):
    fig.add_scatter(x=x, y=[r[key] for r in results[name]], name=name, line={"color": color, "dash": "dash"})
fig.update_layout(height=380, margin={"l": 10, "r": 10, "t": 20, "b": 10}, legend={"orientation": "h"})
st.plotly_chart(fig)

if any(r["cash"] is not None and r["cash"] < 0 for rows in results.values() for r in rows):
    st.error("Cash turns negative in at least one scenario: that plan needs extra funding.")
table = pd.DataFrame(results["Realistic"]).set_index("year")
st.dataframe(table)
st.caption("Model: cost of goods sold keeps its share of revenue; net profit is retained; new debt is long-term and "
           "drawn in year 1; investment is paid from cash in year 1 with no return; working-capital changes and "
           "depreciation are ignored. Missing balance-sheet figures show as empty.")
