import pandas as pd
import plotly.express as px
import streamlit as st

from financial_engine.engine import analyze
from financial_engine.models import FIELD_LABELS
from ui import components as ui, state

ui.page_header("Company Comparison", "Confirm a document, add it here, then confirm the next company's document.")
saved = st.session_state.setdefault("companies", {})
ds = state.dataset()
if ds is not None:
    name = st.text_input("Company name for the current figures", ds.company or ds.source)
    if st.button("Add to comparison", type="primary") and name.strip():
        saved[name.strip()] = ds.copy()
if len(saved) < 2:
    st.info(f"{len(saved)} company added. Add at least two. To compare periods of one company, use Financial Analysis.")
    st.stop()
names = st.multiselect("Companies", list(saved), list(saved))
if len(names) < 2:
    st.stop()
basis = state.settings()["basis"]
results = {n: analyze(saved[n], basis) for n in names}
latest = {n: saved[n].labels[-1] for n in names}
st.caption("Latest period of each: " + "; ".join(f"{n}: {latest[n]}" for n in names))
same_money = len({(saved[n].currency, saved[n].unit) for n in names}) == 1
if not same_money or None in {saved[n].currency for n in names}:
    st.warning("Currency or unit differs or is not stated, so compare ratios, not amounts.")
    same_money = False
rows = {}
if same_money:
    for f in ("revenue", "total_expenses", "operating_expenses", "net_income", "total_assets", "equity"):
        rows[FIELD_LABELS[f]] = {n: saved[n].values(latest[n]).get(f) for n in names}
for m in results[names[0]].metrics[latest[names[0]]]:
    if m.unit != "currency" or same_money:
        rows[m.name] = {n: results[n].value(latest[n], m.key) for n in names}
table = pd.DataFrame(rows).T.dropna(how="all")
st.dataframe(table)
st.caption("Percentages are shown as fractions (0.10 = 10%). Empty cells are missing data.")
pick = st.selectbox("Chart", list(table.index))
st.plotly_chart(px.bar(x=names, y=table.loc[pick, names], labels={"x": "", "y": pick},
                       color_discrete_sequence=["#376B91"]))
values = table.loc[pick, names].dropna()
if len(values) > 1:
    st.write(f"{pick}: highest is {values.astype(float).idxmax()}, lowest is {values.astype(float).idxmin()}. "
             "Check industry, size and accounting policies before judging which is better.")
if st.button("Clear comparison"):
    saved.clear()
    st.rerun()
