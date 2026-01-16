import pandas as pd
import altair as alt
import os


import matplotlib.pyplot as plt
import seaborn as sns


# -------------------------
# 1. LOAD & PREPARE DATA
# -------------------------
def load_data():


    possible_paths = [
        "../data/hospital_er_clean.csv",
        "data/hospital_er_clean.csv",
        "./hospital_er_clean.csv",
        "../hospital_er_clean.csv"
    ]

    df = None
    for path in possible_paths:
        if os.path.exists(path):
            df = pd.read_csv(path)
            break

    if df is None:
        raise FileNotFoundError("CSV file not found in any expected location")

    # CLEAN DATE COLUMN
    df["Patient Admission Date"] = pd.to_datetime(
        df["Patient Admission Date"],
        dayfirst=True,
        errors="coerce"
    )

    # NEW COLUMNS FOR FORECASTING / HEATMAP
    df["Date"] = df["Patient Admission Date"].dt.date
    df["Hour"] = df["Patient Admission Date"].dt.hour
    df["Day"] = df["Patient Admission Date"].dt.day_name()
    df["Department Referral"] = df["Department Referral"].astype(str).str.strip().str.title()

    return df



# -------------------------
# 2. HOURLY CHART
# -------------------------
def hourly_chart(df):
    hourly = df.groupby("Hour").size().reset_index(name="Patients")

    chart = alt.Chart(hourly).mark_line(point=True).encode(
        x="Hour",
        y="Patients"
    ).properties(title="Hourly Patient Traffic")

    return chart



# -------------------------
# 3. DAILY CHART
# -------------------------
def daily_chart(df):
    daily = df.groupby("Date").size().reset_index(name="Patients")

    chart = alt.Chart(daily).mark_area().encode(
        x="Date",
        y="Patients"
    ).properties(title="Daily Patient Trend")

    return chart

def satisfaction_by_department(df):
    dep_scores = df.groupby("Department Referral")["Patient Satisfaction Score"].mean().reset_index()

    chart = alt.Chart(dep_scores).mark_bar().encode(
        x="Department Referral",
        y="Patient Satisfaction Score"
    ).properties(title="Average Satisfaction Score by Department")

    return chart
def satisfaction_by_age_group(df):
    age_scores = df.groupby("Age Group")["Patient Satisfaction Score"].mean().reset_index()

    chart = alt.Chart(age_scores).mark_bar().encode(
        x="Age Group:N",
        y="Patient Satisfaction Score:Q",
        tooltip=["Age Group", "Patient Satisfaction Score"]
    ).properties(title="Satisfaction Score by Age Group")

    return chart
def satisfaction_by_day(df):
    day_scores = df.groupby("Day")["Patient Satisfaction Score"].mean().reset_index()

    chart = alt.Chart(day_scores).mark_line(point=True).encode(
        x="Day:N",
        y="Patient Satisfaction Score:Q",
        tooltip=["Day", "Patient Satisfaction Score"]
    ).properties(title="Satisfaction Score by Day of Week")

    return chart
def satisfaction_distribution(df):
    chart = alt.Chart(df).mark_bar().encode(
        x=alt.X("Patient Satisfaction Score:Q", bin=True),
        y="count()"
    ).properties(title="Satisfaction Score Distribution")

    return chart
def satisfaction_heatmap(df):

    if df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No Data Available", ha="center", va="center")
        ax.axis("off")
        return fig

    heatmap_data = df.pivot_table(
        index="Day",
        columns="Hour",
        values="Patient Satisfaction Score",
        aggfunc="mean"
    ).fillna(0)

    ordered_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heatmap_data = heatmap_data.reindex(ordered_days)

    plt.figure(figsize=(12, 5))
    sns.heatmap(heatmap_data, annot=False, cmap="Blues")

    plt.title("Satisfaction Score Heatmap (Day × Hour)")
    plt.xlabel("Hour")
    plt.ylabel("Day")

    return plt
def generate_recommendations(df):
    rec = []

    # 1. Busy Hour Recommendation
    busiest_hour = df.groupby("Hour")["cd Patient Id"].count().idxmax()
    rec.append(f"🕒 Peak patient load occurs at **{busiest_hour}:00**. Add more staff during this hour.")

    # 2. Low Satisfaction Department
    lowest_dep = df.groupby("Department Referral")["Patient Satisfaction Score"].mean().idxmin()
    rec.append(f"📉 Lowest satisfaction in **{lowest_dep}**. Consider service improvement.")

    # 3. Age Group Patterns
    low_age = df.groupby("Age Group")["Patient Satisfaction Score"].mean().idxmin()
    rec.append(f"👶 Patients in **{low_age}** report lower satisfaction. Consider targeted communication.")

    # 4. Long Wait Time Warning
    avg_wait = df["Patient Waittime"].mean()
    if avg_wait > 30:
        rec.append("⏳ Average wait time exceeds **30 mins** — increase triage speed.")
    else:
        rec.append("⚡ ER wait time performance is good. Continue current workflow.")

    return rec
def traffic_explanation(df):
    busy_hour = df.groupby("Hour")["cd Patient Id"].count().idxmax()
    avg_wait = round(df["Patient Waittime"].mean(), 1)

    explanation = f"""
### 📌 Why is {busy_hour}:00 so busy?

- This hour sees the highest patient arrivals.
- Higher footfall often leads to increased wait times.
- Average wait time across all hours is **{avg_wait} minutes**.
- Consider adding staff or triage support between busy slots.
"""
    return explanation



def daily_trend_insight(df):
    daily = df.groupby("Day")["cd Patient Id"].count()

    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    weekend = ["Saturday", "Sunday"]

    weekday_avg = daily[daily.index.isin(weekdays)].mean()
    weekend_avg = daily[daily.index.isin(weekend)].mean()

    busiest_day = daily.idxmax()
    slowest_day = daily.idxmin()

    txt = f"""
### 📊 Daily Trend Insights

- **Busiest Day:** {busiest_day}
- **Slowest Day:** {slowest_day}
- **Weekday Avg Patients:** {round(weekday_avg, 1)}
- **Weekend Avg Patients:** {round(weekend_avg, 1)}

💡 **Insight:**  
{"Weekends are busier — more emergency walk-ins." if weekend_avg > weekday_avg else "Weekdays are busier — more scheduled admissions."}
"""

    return txt
def satisfaction_insight(df):
    avg_scores = df.groupby("Department Referral")["Patient Satisfaction Score"].mean()

    if avg_scores.empty:
        return "⚠️ No satisfaction data available."

    overall = avg_scores.mean()

    # If only 1 department → show meaningful text
    if len(avg_scores) == 1:
        dept = avg_scores.index[0]
        value = avg_scores.iloc[0]

        return f"""
        ### 😃 Satisfaction Trend Insights

        - **Overall Average Satisfaction:** {overall:.2f}
        - **Only Department Available:** **{dept}**
        - **Satisfaction Score:** {value:.2f}

        🔍 *Insight:*  
        The selected department has stable satisfaction since no comparison with other departments is possible.
        """

    # If multiple departments → normal logic
    highest_dept = avg_scores.idxmax()
    lowest_dept = avg_scores.idxmin()

    return f"""
    ### 😃 Satisfaction Trend Insights

    - **Overall Average Satisfaction:** {overall:.2f}
    - **Highest Satisfaction Department:** **{highest_dept}** ({avg_scores[highest_dept]:.2f})
    - **Lowest Satisfaction Department:** **{lowest_dept}** ({avg_scores[lowest_dept]:.2f})

    🔍 *Insight:*  
    High satisfaction suggests good service flow, while lower-rated departments may need process improvements.
    """







def waittime_insight(df):
    wait_avg = df["Patient Waittime"].mean()

    # Peak hour (highest wait time)
    peak_hour = df.groupby("Hour")["Patient Waittime"].mean().idxmax()

    # Best hour
    low_hour = df.groupby("Hour")["Patient Waittime"].mean().idxmin()

    txt = f"""
### ⏳ Wait Time Insights

- **Average Wait Time:** {round(wait_avg,1)} minutes
- **Longest Wait Time Hour:** {peak_hour}:00
- **Shortest Wait Time Hour:** {low_hour}:00

💡 **Insight:**  
Increase staff coverage around **{peak_hour}:00** to reduce delays and patient dissatisfaction.
"""

    return txt






# -------------------------
# 6. HEATMAP (DAY vs HOUR)
# -------------------------
def admission_heatmap(df):

    # If no data is available, return a blank figure
    if df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No Data Available for This Department",
                ha='center', va='center', fontsize=14)
        ax.axis("off")
        return fig

    # If Hour or Day columns missing
    if "Hour" not in df.columns or "Day" not in df.columns:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "Hour / Day columns missing", 
                ha='center', va='center', fontsize=14)
        ax.axis("off")
        return fig

    heatmap_data = df.pivot_table(
        index="Day",
        columns="Hour",
        values="cd Patient Id",
        aggfunc="count"
    ).fillna(0)

    # If pivot table is empty
    if heatmap_data.size == 0:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No Data Available", 
                ha='center', va='center', fontsize=14)
        ax.axis("off")
        return fig

    ordered_days = ["Monday", "Tuesday", "Wednesday", "Thursday",
                    "Friday", "Saturday", "Sunday"]
    heatmap_data = heatmap_data.reindex(ordered_days)

    plt.figure(figsize=(12, 5))
    sns.heatmap(heatmap_data, cmap="Blues", linewidths=.5)

    plt.title("Hospital Admission Heatmap (Day vs Hour)")
    plt.xlabel("Hour of Day")
    plt.ylabel("Day")

    return plt


