import streamlit as st
from chatbots import ask_chatbot
from charts import (
    load_data,
    hourly_chart,
    daily_chart,
    satisfaction_by_department,
    admission_heatmap,
    satisfaction_heatmap,
    satisfaction_by_age_group,
    satisfaction_by_day,
    satisfaction_distribution,
    generate_recommendations,
    traffic_explanation,
    daily_trend_insight,
    satisfaction_insight,
    waittime_insight,
    
)

# ----------------------------
# Load Data
# ----------------------------
df = load_data()


st.title("🏥 Hospital ER AI Assistant")
st.write("Ask questions about hospital traffic, wait times, busy hours, predictions, and more.")


# ----------------------------
# CHATBOT SECTION
# ----------------------------
user_input = st.text_input("Ask something:")

if user_input:
    with st.spinner("Thinking..."):
        result = ask_chatbot(user_input)
    st.success(result)

st.divider()


# ----------------------------
# SIDEBAR FILTERS
# ----------------------------
st.sidebar.header("Filters")

department_selected = st.sidebar.selectbox(
    "Select Department",
    df["Department Referral"].unique()
)

filtered_df = df[df["Department Referral"] == department_selected]


# ----------------------------
# CHARTS
# ----------------------------
st.header("📊 Data Insights")

if st.checkbox("Show AI Recommendations"):
    recs = generate_recommendations(filtered_df)
    for r in recs:
        st.info(r)

if st.checkbox("Show Hourly Patient Traffic"):
    chart = hourly_chart(filtered_df)
    st.altair_chart(chart, use_container_width=True)

    with st.expander("📘 Why is this hour busy?"):
     st.markdown(traffic_explanation(filtered_df))
  


if st.checkbox("Show Daily Patient Trend"):
    chart = daily_chart(filtered_df)
    st.altair_chart(chart, use_container_width=True)
    st.markdown(daily_trend_insight(filtered_df))

if st.checkbox("Show Satisfaction Score by Department"):
    chart = satisfaction_by_department(filtered_df)
    st.altair_chart(chart, use_container_width=True)
    st.markdown(satisfaction_insight(filtered_df))


if st.checkbox("Show Satisfaction Score by Age Group"):
    chart = satisfaction_by_age_group(filtered_df)
    st.altair_chart(chart, use_container_width=True)

if st.checkbox("Show Satisfaction Score by Day"):
    chart = satisfaction_by_day(filtered_df)
    st.altair_chart(chart, use_container_width=True)

if st.checkbox("Show Satisfaction Distribution"):
    chart = satisfaction_distribution(filtered_df)
    st.altair_chart(chart, use_container_width=True)

if st.checkbox("Show Satisfaction Heatmap"):
    st.pyplot(satisfaction_heatmap(filtered_df))

if st.checkbox("Show Wait Time Insights"):
    st.markdown(waittime_insight(filtered_df))


# ----------------------------
# FORECASTING
# ----------------------------







# ----------------------------
# HEATMAP
# ----------------------------
st.subheader("🔥 Admission Peak Hours Heatmap")
st.pyplot(admission_heatmap(filtered_df))
if filtered_df.empty:
    st.warning("⚠ No data available for this department.")


