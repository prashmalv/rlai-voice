import streamlit as st
import pandas as pd
import requests
import time
import os
from datetime import datetime

# ---------------- CONFIG ------------------
st.set_page_config(page_title="Hyundai Feedback Dashboard", layout="wide")

# State initialization
if "calls" not in st.session_state:
    st.session_state.calls = []

API_KEY ="bn-f12c8f4385104148ae330b2687e1e25f"
AGENT_ID ="30044906-1c0b-456e-ae80-225992cbfa21"
# ---------------- UI: SIDEBAR CONFIG ------------------
st.sidebar.header("Bolna.ai Configuration")
#API_KEY = st.sidebar.text_input("Your Bolna.ai API Key", type="password") #bn-f12c8f4385104148ae330b2687e1e25f
#AGENT_ID = st.sidebar.text_input("Agent ID") #30044906-1c0b-456e-ae80-225992cbfa21

if st.sidebar.button("Test API Connection"):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "agent_id": AGENT_ID,
        "recipient_phone_number": "+919450193800", # +919990386001, +919326752711
        "user_data": {
            "customer_name": "Test User"
        }
    }
    response = requests.post("https://api.bolna.ai/call", headers=headers, json=payload)
    if response.status_code in (200, 201):
        st.sidebar.success("✅ API and Agent ID are valid.")
    elif response.status_code == 401:
        st.sidebar.error("❌ Unauthorized. Check your API key.")
    elif response.status_code == 404:
        st.sidebar.error("❌ Invalid Agent ID or endpoint.")
    else:
        st.sidebar.error(f"❌ Error: {response.status_code} - {response.text}")

# ---------------- UI: FILE UPLOAD ------------------
st.title("📞 Hyundai Customer Feedback Calling Dashboard")
file = st.file_uploader("Upload Excel or CSV file with customer data", type=["xlsx", "csv"])

if file:
    # Read file
    if file.name.endswith(".csv"):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)

    # Preview and trim to 10
    df = df.head(10)
    st.write("### Contact Preview (First 10)", df)

    if st.button("Start Calling") and API_KEY and AGENT_ID:
        st.success("Calling started. Monitoring in progress...")

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }

        for index, row in df.iterrows():
            num = str(row["customer_number"]).strip()
            phone = num if num.startswith("+") else f"+{num}"
            #phone = f"+{str(row['customer_number']).strip()}" #str(row["customer_number"])
            payload = {
                "agent_id": AGENT_ID,
                "recipient_phone_number": phone,
                "user_data": {
                    "customer_name": row.get("customer_name", ""),
                    "dealer": row.get("dealer_name", ""),
                    "car_model": row.get("car_model", "")
                }
            }
            #response = requests.post("https://api.bolna.ai/call", headers=headers, json=payload)
            #call_id = None
            #status = "Failed to start"
            response = requests.post("https://api.bolna.ai/call", headers=headers, json=payload)
            call_id = None
            status = "Failed to start"
            if response.ok:
                call_id = response.json().get("id")
                status = "Initiated"
            else:
                st.error(f"API Error for {row['customer_name']}: {response.status_code} - {response.text}")

            if response.ok:
                call_id = response.json().get("id")
                status = "Initiated"
            st.session_state.calls.append({
                "name": row.get("customer_name"),
                "number": phone,
                "call_id": call_id,
                "status": status,
                "start_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "transcript": None,
                "recording_url": None
            })

# ---------------- POLLING AND MONITORING ------------------
if st.button("🔁 Refresh Call Status"):
    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }
    updated_calls = []
    for call in st.session_state.calls:
        if call["call_id"] and call["status"] != "Completed":
            res = requests.get(f"https://api.bolna.ai/executions/{call['call_id']}", headers=headers)
            if res.ok:
                data = res.json()
                status = data.get("status")
                call["status"] = status.capitalize()
                if status == "completed":
                    call["end_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    call["transcript"] = data.get("transcript")
                    call["recording_url"] = data.get("telephony_data", {}).get("recording_url")
                    call["duration"] = data.get("telephony_data", {}).get("duration")
                    call["ended_by"] = data.get("telephony_data", {}).get("ended_by")
                    # Save transcript and audio
                    with open(f"{call['call_id']}_transcript.txt", "w", encoding="utf-8") as f:
                        f.write(call["transcript"] or "")
                    if call["recording_url"]:
                        audio = requests.get(call["recording_url"])
                        if audio.ok:
                            with open(f"{call['call_id']}.mp3", "wb") as af:
                                af.write(audio.content)
        updated_calls.append(call)
    st.session_state.calls = updated_calls
    st.success("Status updated.")

# ---------------- UI: DASHBOARD TABLE ------------------
if st.session_state.calls:
    st.write("### 📊 Call Dashboard")
    dashboard_data = []
    for call in st.session_state.calls:
        dashboard_data.append({
            "Name": call["name"],
            "Phone": call["number"],
            "Status": call["status"],
            "Start Time": call.get("start_time", "-"),
            "End Time": call.get("end_time", "-"),
            "Duration (s)": call.get("duration", "-"),
            "Ended By": call.get("ended_by", "-"),
            "Transcript": "✅" if call.get("transcript") else "❌",
            "Recording": "✅" if call.get("recording_url") else "❌"
        })
    st.dataframe(pd.DataFrame(dashboard_data))

    for call in st.session_state.calls:
        if call.get("transcript") or call.get("recording_url"):
            with st.expander(f"📞 {call['name']} — Transcript & Recording"):
                if call.get("transcript"):
                    st.write("**Transcript:**")
                    st.text(call["transcript"])
                    st.download_button("📄 Download Transcript", data=call["transcript"], file_name=f"{call['call_id']}_transcript.txt")
                if call.get("recording_url"):
                    audio_file = f"{call['call_id']}.mp3"
                    if os.path.exists(audio_file):
                        with open(audio_file, "rb") as f:
                            st.download_button("🎧 Download Recording", f, file_name=audio_file)
                st.write("---")

