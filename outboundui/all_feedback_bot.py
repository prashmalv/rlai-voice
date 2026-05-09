import pandas as pd
import time
import requests
import os

# -------- CONFIGURATION --------
API_KEY = "bn-f12c8f4385104148ae330b2687e1e25f"      # Paste your Bolna API Key here
AGENT_ID = "30044906-1c0b-456e-ae80-225992cbfa21"    # Paste your Agent ID from Bolna
FILE_NAME = "rlaivoice/outboundui/hyncall.xlsx"   # Change if using CSV like 'contacts.csv'

# Base URLs
CALL_URL = "https://api.bolna.ai/call"
EXEC_URL = "https://api.bolna.ai/executions"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# -------- READ CONTACTS --------
if FILE_NAME.endswith(".xlsx"):
    df = pd.read_excel(FILE_NAME)
else:
    df = pd.read_csv(FILE_NAME)

contacts = df.head(10).to_dict(orient='records')

# -------- MAKE CALLS --------
call_ids = []

for contact in contacts:
    payload = {
        "agent_id": AGENT_ID,
        "recipient_phone_number": str(contact["customer_number"]),
        "user_data": {
            "customer_name": contact["customer_name"],
            "dealer": contact["dealer_name"],
            "car_model": contact["car_model"]
        }
    }
    response = requests.post(CALL_URL, headers=HEADERS, json=payload)
    if response.ok:
        call_id = response.json().get("id")
        print(f"✅ Call started for {contact['customer_name']}, Call ID: {call_id}")
        call_ids.append((call_id, contact["customer_name"]))
    else:
        print(f"❌ Failed to start call for {contact['customer_name']} - {response.text}")

# -------- POLL RESULTS --------
for call_id, name in call_ids:
    print(f"\n📞 Polling result for {name} (ID: {call_id}) ...")
    status = None
    while status not in ("completed", "failed"):
        res = requests.get(f"{EXEC_URL}/{call_id}", headers=HEADERS)
        if res.ok:
            result = res.json()
            status = result.get("status")
            print(f"⏳ Status: {status}")
            if status not in ("completed", "failed"):
                time.sleep(5)
        else:
            print("⚠️ Error fetching execution.")
            break

    if status == "completed":
        transcript = result.get("transcript", "")
        with open(f"{call_id}_{name}_transcript.txt", "w", encoding="utf-8") as f:
            f.write(transcript)
        print("📝 Transcript saved.")

        recording_url = result.get("telephony_data", {}).get("recording_url")
        if recording_url:
            audio = requests.get(recording_url)
            if audio.ok:
                with open(f"{call_id}_{name}.mp3", "wb") as f:
                    f.write(audio.content)
                print("🎧 Audio saved.")
            else:
                print("❌ Failed to download audio.")
        else:
            print("❌ No recording URL found.")
