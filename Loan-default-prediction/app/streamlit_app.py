from pathlib import Path
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Loan Default Prediction", page_icon="💳")

@st.cache_resource
def load():
    return joblib.load(Path(__file__).resolve().parents[1] / "models" / "model.joblib")

art = load()
st.title("💳 Loan Default Prediction")
st.caption("Demo project trained on the Give Me Some Credit dataset. Not for real lending decisions.")

with st.form("borrower"):
    a, b = st.columns(2)
    values = {
        "age": a.number_input("Age", 18, 100, 35),
        "MonthlyIncome": b.number_input("Monthly income (dataset currency units)", 0, 1_000_000, 5000),
        "DebtRatio": a.number_input("Debt ratio (monthly debt ÷ income)", 0.0, 10.0, 0.30),
        "RevolvingUtilizationOfUnsecuredLines": b.number_input("Credit utilization (0.5 = 50%)", 0.0, 5.0, 0.30),
        "NumberOfOpenCreditLinesAndLoans": a.number_input("Open credit lines and loans", 0, 60, 8),
        "NumberRealEstateLoansOrLines": b.number_input("Real estate loans", 0, 50, 1),
        "NumberOfTime30-59DaysPastDueNotWorse": a.number_input("Times 30-59 days late", 0, 20, 0),
        "NumberOfTime60-89DaysPastDueNotWorse": b.number_input("Times 60-89 days late", 0, 20, 0),
        "NumberOfTimes90DaysLate": a.number_input("Times 90+ days late", 0, 20, 0),
        "NumberOfDependents": b.number_input("Dependents", 0, 20, 0),
    }
    submitted = st.form_submit_button("Predict")

if submitted:
    X = pd.DataFrame([values])[art["features"]].astype(float)
    score = art["model"].predict_proba(X)[0, 1]
    st.metric("Risk score (0-100)", f"{score * 100:.0f}")
    if score >= art["threshold"]:
        st.error("High default risk")
    else:
        st.success("Lower default risk")
    st.caption("The score ranks risk. It is not a calibrated probability of default.")
