from datetime import date, timedelta

import pandas as pd
import streamlit as st

from budget import LABELS
from planner import plan_trip

st.set_page_config(page_title="AI Travel Planner", page_icon="✈️", layout="wide")

st.title("✈️ AI Travel Planner")
st.caption("An AI agent with 3 tools: live weather · ML flight-price model · web search")

# ---------- Input form ----------
with st.form("trip_form"):
    col1, col2 = st.columns(2)
    with col1:
        origin = st.text_input("Flying from", "New York")
        destination = st.text_input("Destination", "Paris")
        start_date = st.date_input(
            "Start date", value=date.today() + timedelta(days=14), min_value=date.today()
        )
        days = st.number_input("Number of days", min_value=1, max_value=14, value=3)
    with col2:
        budget = st.number_input("Total budget (USD)", min_value=100, max_value=50000, value=1500, step=100)
        interests = st.text_input("Interests", "food, art")
        travel_class = st.selectbox("Class", ["Economy", "Business"])

    submitted = st.form_submit_button("Plan my trip 🚀", type="primary")

# ---------- Run the agent ----------
if submitted:
    if not destination.strip() or not origin.strip():
        st.error("Please enter both where you're flying from and your destination.")
        st.stop()

    with st.spinner("Checking weather, predicting flight prices, searching the web and planning..."):
        try:
            result = plan_trip(origin, destination, start_date, days, budget, interests, travel_class)
        except Exception as error:
            st.error(f"Something went wrong: {error}")
            st.stop()

    st.success("Your trip plan is ready!")

    # ---------- Budget check (all math done in Python) ----------
    st.subheader("💰 Budget check")
    low, high = result["total_low"], result["total_high"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Your budget", f"${budget:,}")
    c2.metric("Estimated total", f"${low:,} – ${high:,}")
    left_over = budget - high
    c3.metric(
        "Left over (worst case)",
        f"${left_over:,}" if left_over >= 0 else f"-${abs(left_over):,}",
    )

    if result["status"] == "within":
        st.success("✅ This trip fits your budget, even at the high estimate.")
    elif result["status"] == "tight":
        st.warning("⚠️ This trip might go over budget at the high estimate. See the plan for ways to save.")
    else:
        st.error("❌ This trip is over budget even at the low estimate. See the plan for what to cut.")

    # ---------- Results ----------
    tab_plan, tab_budget, tab_flight, tab_weather, tab_sources = st.tabs(
        ["🗺️ Trip plan", "💰 Budget", "✈️ Flight advice", "🌤️ Weather", "🔎 Sources"]
    )
    with tab_plan:
        st.markdown(result["plan"])
    with tab_budget:
        table = pd.DataFrame(
            [{"Category": LABELS[key], "Low (USD)": lo, "High (USD)": hi}
             for key, (lo, hi) in result["costs"].items()]
        )
        st.dataframe(table, hide_index=True)
        st.caption("The AI estimates each category; Python adds up the totals so the math is always correct.")
    with tab_flight:
        st.info(result["flight_advice"])
    with tab_weather:
        st.text(result["weather"])
    with tab_sources:
        st.caption("Raw web search results the AI was allowed to use:")
        st.markdown(result["places"].replace("$", "\\$"))  # stop $ signs being read as math