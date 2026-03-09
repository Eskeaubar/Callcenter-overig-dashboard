import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Callcenter Dashboard", layout="wide")

st.title("📞 Callcenter Overig Analyse Dashboard")

uploaded_file = st.file_uploader("Upload CRM Excel", type=["xlsx"])

if uploaded_file:

    df = pd.read_excel(uploaded_file)

    required_cols = ["Onderwerp","Beschrijving","Gemaakt op","Gemaakt door"]

    for col in required_cols:
        if col not in df.columns:
            st.error(f"Kolom ontbreekt: {col}")
            st.stop()

    df["Beschrijving"] = df["Beschrijving"].astype(str).str.lower()

    df["Gemaakt op"] = pd.to_datetime(df["Gemaakt op"], dayfirst=True)

    df["datum"] = df["Gemaakt op"].dt.date

    split = df["Onderwerp"].astype(str).str.split(r"\s-\s-\s", expand=True)

    df["Onderwerp_type"] = split[0].fillna("Onbekend")
    df["Onderwerp_cat"] = split[1].fillna("Onbekend")
    df["Onderwerp_sub"] = split[2].fillna("Onbekend")

    total_calls = len(df)

    st.header("📊 KPI Overzicht")

    col1,col2 = st.columns(2)

    col1.metric("Totaal aantal calls", total_calls)

    overig_calls = (df["Onderwerp_sub"].str.lower()=="overig").sum()

    col2.metric("Aantal Overig calls", overig_calls)

    # OVERIG FLAG
    df["Overig_flag"] = df["Onderwerp_sub"].str.lower()=="overig"

    # ========================
    # MEDEWERKER ANALYSE
    # ========================

    st.header("👨‍💼 Overig Analyse per Medewerker")

    agent_stats = df.groupby("Gemaakt door").agg(

        totaal_calls=("Onderwerp","count"),
        overig_calls=("Overig_flag","sum")

    ).reset_index()

    agent_stats["overig_percentage"] = (
        agent_stats["overig_calls"] /
        agent_stats["totaal_calls"] * 100
    ).round(2)

    # Ranking percentage

    st.subheader("🏆 Ranking op percentage Overig")

    ranking_percentage = agent_stats.sort_values(
        "overig_percentage",
        ascending=False
    )

    st.dataframe(
        ranking_percentage,
        use_container_width=True
    )

    # Ranking aantal

    st.subheader("📞 Ranking op aantal Overig calls")

    ranking_aantal = agent_stats.sort_values(
        "overig_calls",
        ascending=False
    )

    st.dataframe(
        ranking_aantal,
        use_container_width=True
    )

    # ========================
    # GRAFIEKEN
    # ========================

    st.header("📈 Visualisaties")

    fig1 = px.bar(
        ranking_percentage,
        x="Gemaakt door",
        y="overig_percentage",
        title="Percentage Overig per medewerker"
    )

    st.plotly_chart(fig1, use_container_width=True)

    fig2 = px.bar(
        ranking_aantal,
        x="Gemaakt door",
        y="overig_calls",
        title="Aantal Overig calls per medewerker"
    )

    st.plotly_chart(fig2, use_container_width=True)
