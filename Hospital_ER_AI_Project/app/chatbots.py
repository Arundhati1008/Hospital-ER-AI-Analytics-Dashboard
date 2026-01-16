import pandas as pd
from openai import OpenAI

client = OpenAI()

# Load your ER dataset inside chatbot
import pandas as pd
import os

def load_chatbot_data():
    possible_paths = [
        "data/hospital_er_clean.csv",              # project/data folder
        "Hospital ER_Data.csv",                    # fallback name
        "hospital_er_clean.csv",                   # same folder
        "./hospital_er_clean.csv",                 # relative path
        "../hospital_er_clean.csv",                # parent folder
        "../data/hospital_er_clean.csv",           # parent / data
        "app/hospital_er_clean.csv",               # inside app folder
        "./app/hospital_er_clean.csv",             # relative app folder
        "../app/hospital_er_clean.csv",            # parent/app
        "C:/Users/aditi/Documents/Hospital_ER_AI_Project/app/hospital_er_clean.csv",  # your absolute path
        "C:/Users/aditi/Documents/Hospital_ER_AI_Project/data/hospital_er_clean.csv"
    ]

    for path in possible_paths:
        if os.path.exists(path):
            print(f"📌 Loaded CSV from: {path}")
            return pd.read_csv(path)

    raise FileNotFoundError("❌ CSV NOT FOUND in ANY expected location. Please check file placement.")
df = load_chatbot_data()
df = load_chatbot_data()

# --- FIX MISSING COLUMNS ---
# Convert admission date to datetime
df["Patient Admission Date"] = pd.to_datetime(df["Patient Admission Date"], errors="coerce")

# Create Hour column
df["Hour"] = df["Patient Admission Date"].dt.hour

# Create Date column
df["Date"] = df["Patient Admission Date"].dt.date

# Create Day column
df["Day"] = df["Patient Admission Date"].dt.day_name()

# Drop rows with missing hour values
df = df.dropna(subset=["Hour"])

# --- STATIC INSIGHTS USED BY CHATBOT ---
try:
    busiest_hour = int(df["Hour"].value_counts().idxmax())
except:
    busiest_hour = "Not Available"

try:
    busiest_day = df["Day"].value_counts().idxmax()
except:
    busiest_day = "Not Available"

try:
    avg_wait = round(df["Patient Waittime"].mean(), 2)
except:
    avg_wait = "Not Available"

try:
    avg_satisfaction = round(df["Patient Satisfaction Score"].mean(), 2)
except:
    avg_satisfaction = "Not Available"


# Create a small data summary for GPT
hospital_summary = f"""
Hospital ER Quick Data Summary:
- Average satisfaction score: {df['Patient Satisfaction Score'].mean():.2f}
- Highest satisfaction: {df.groupby('Department Referral')['Patient Satisfaction Score'].mean().max():.2f}
- Lowest satisfaction: {df.groupby('Department Referral')['Patient Satisfaction Score'].mean().min():.2f}

- Busiest hour: {df['Hour'].value_counts().idxmax()}h
- Least busy hour: {df['Hour'].value_counts().idxmin()}h

- Most referred department: {df['Department Referral'].value_counts().idxmax()}
- Peak day: {df['Day'].value_counts().idxmax()}
"""

def ask_chatbot(question):
    """Chatbot that answers using REAL hospital data"""

    system_message = f"""
    You are an AI assistant for a Hospital ER.
    ALWAYS answer using the real statistical data shown below.

    {hospital_summary}

    If user asks for:
    - busy hours → use 'Hour' counts
    - satisfaction → use actual averages
    - peak days → use 'Day' counts
    - referrals → use 'Department Referral' data
    - wait time → do not guess, ask user for age/hour/patient load
    """

    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": question}
        ]
    )

    return completion.choices[0].message.content

