import streamlit as st
import pandas as pd
import requests
import os
import io
from datetime import datetime
from openpyxl import Workbook

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Mia Birthday Caller",
    page_icon="🎂",
    layout="wide"
)

# ─────────────────────────────────────────────
# CONFIG  —  fill AGENT_ID once Bolna agent is ready
# ─────────────────────────────────────────────
API_KEY  = "bn-f12c8f4385104148ae330b2687e1e25f"
AGENT_ID = "6b1902c0-1a5d-4b0d-b084-218ee94d6ae0"
BOLNA_URL = "https://api.bolna.ai"

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
if "calls" not in st.session_state:
    st.session_state.calls = []

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def normalise_phone(raw: str) -> str:
    raw = str(raw).strip()
    digits = "".join(c for c in raw if c.isdigit() or c == "+")
    if digits.startswith("+"):
        return digits
    if len(digits) == 10:
        return "+91" + digits
    return "+" + digits


def is_todays_birthday(value) -> bool:
    """Return True if the value matches today's DD-MM or DD/MM."""
    today = datetime.today()
    if pd.isna(value):
        return False
    if isinstance(value, (datetime,)):
        return value.day == today.day and value.month == today.month
    s = str(value).strip()
    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%d-%m", "%d/%m",
                "%Y-%m-%d", "%m/%d/%Y", "%m-%d"):
        try:
            d = datetime.strptime(s, fmt)
            return d.day == today.day and d.month == today.month
        except ValueError:
            continue
    return False


def make_sample_excel() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Mia Customers"
    ws.append(["customer_name", "customer_number", "birthday"])
    sample = [
        ("Priya Sharma",   "9876543210", "15-05-1990"),
        ("Ananya Verma",   "+919812345678", "26-02-1995"),
        ("Sunita Mehta",   "9701234567", "26-02"),
        ("Kavya Reddy",    "9988776655", "10-03-2000"),
    ]
    for row in sample:
        ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.image(
        "https://yt3.googleusercontent.com/AYkmqM1WLvgkcCxgG-ueWKa996bkx8BCipUKDGbqkb7cq8CF4ErBtHGhTu4opnqAEzWrn4s_dg=s160-c-k-c0x00ffffff-no-rj",
        width=64
    )
    st.markdown("## 🎀 Mia Birthday Caller")
    st.caption("Powered by RLAI Voice")
    st.divider()

    st.markdown("### Agent Settings")
    agent_id_input = st.text_input(
        "RLAI Agent ID",
        value=AGENT_ID,
        help="Paste the Mia Birthday agent ID from the RLAI Voice platform"
    )

    st.divider()
    st.markdown("### Test Connection")
    test_phone = st.text_input("Test Phone Number", placeholder="+919876543210")
    if st.button("📞 Test Call"):
        if not agent_id_input or "PASTE" in agent_id_input:
            st.error("Set a valid Agent ID first.")
        elif not test_phone:
            st.error("Enter a phone number.")
        else:
            h = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
            p = {
                "agent_id": agent_id_input,
                "recipient_phone_number": normalise_phone(test_phone),
                "user_data": {"customer_name": "Test User"}
            }
            r = requests.post(f"{BOLNA_URL}/call", headers=h, json=p)
            if r.status_code in (200, 201):
                st.success("✅ Test call placed!")
            elif r.status_code == 401:
                st.error("❌ Invalid API key.")
            elif r.status_code == 404:
                st.error("❌ Invalid Agent ID.")
            else:
                st.error(f"❌ {r.status_code}: {r.text}")

    st.divider()
    st.markdown("### Excel Template")
    st.download_button(
        "📥 Download Sample Excel",
        data=make_sample_excel(),
        file_name="mia_birthday_customers_template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    st.caption("Columns: customer_name · customer_number · birthday")

# ─────────────────────────────────────────────
# MAIN HEADER
# ─────────────────────────────────────────────
col_logo, col_title = st.columns([1, 8])
with col_logo:
    st.image(
        "https://yt3.googleusercontent.com/AYkmqM1WLvgkcCxgG-ueWKa996bkx8BCipUKDGbqkb7cq8CF4ErBtHGhTu4opnqAEzWrn4s_dg=s160-c-k-c0x00ffffff-no-rj",
        width=56
    )
with col_title:
    st.title("🎂 Mia by Tanishq — Birthday Calling Campaign")
    st.caption(f"Today: **{datetime.today().strftime('%A, %d %B %Y')}**")

st.divider()

# ─────────────────────────────────────────────
# BIRTHDAY MESSAGE PREVIEW
# ─────────────────────────────────────────────
with st.expander("🗒️ Birthday Message (Voice Agent Script)", expanded=False):
    st.markdown("""
> Hi **[Name]** 🎉
>
> A very happy birthday from all of us at **Mia by Tanishq**.
>
> We hope your day is filled with moments that make your heart happy…
> and a year ahead that brings you confidence, joy, and beautiful surprises.
>
> On this special day we offer you **up to 10% off** your purchase —
> because you are precious, every day. 💛
    """)

st.divider()

# ─────────────────────────────────────────────
# FILE UPLOAD
# ─────────────────────────────────────────────
st.subheader("📂 Upload Customer Excel")
file = st.file_uploader(
    "Upload Excel (.xlsx) or CSV with columns: customer_name, customer_number, birthday",
    type=["xlsx", "csv"]
)

if file:
    df = pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)

    # Normalise columns FIRST: "Customer Name" → "customer_name"
    df.columns = df.columns.str.strip().str.lower().str.replace(r'\s+', '_', regex=True)

    # Validate required columns (after normalisation so "Customer Name" → "customer_name" passes)
    required = {"customer_name", "customer_number"}
    missing = required - set(df.columns)
    if missing:
        st.error(f"❌ Missing columns: {', '.join(missing)}. Please check your file.")
        st.stop()

    # ── Mapping info ──────────────────────────────
    st.info(
        "**Field mapping to Voice Agent:**  "
        "`customer_name` (Excel) → `user_data.customer_name` → `{{customer_name}}` in agent prompt  |  "
        "`customer_number` (Excel) → recipient phone number"
    )

    # ── Birthday filter ──────────────────────────
    has_birthday_col = "birthday" in df.columns
    today_str = datetime.today().strftime("%d %B")

    col1, col2 = st.columns([2, 1])
    with col1:
        if has_birthday_col:
            filter_today = st.checkbox(
                f"🎂 Call only today's birthdays ({today_str})",
                value=True,
                help="Filters rows where birthday matches today's date"
            )
        else:
            filter_today = False
            st.info("ℹ️ No 'birthday' column found — all rows will be included.")

    with col2:
        delay_sec = st.number_input(
            "Delay between calls (seconds)", min_value=2, max_value=60, value=5,
            help="Gap between consecutive calls to avoid rate limits"
        )

    # Apply filter
    if filter_today and has_birthday_col:
        df_to_call = df[df["birthday"].apply(is_todays_birthday)].copy()
    else:
        df_to_call = df.copy()

    # ── Preview ──────────────────────────────────
    st.markdown(f"### 👥 Customers to Call — **{len(df_to_call)}** found")

    if df_to_call.empty:
        st.warning(f"No customers have birthdays today ({today_str}). Uncheck the filter to call all.")
        st.stop()

    # Show preview with explicit agent field column
    preview_df = df_to_call[["customer_name", "customer_number"] + (["birthday"] if "birthday" in df_to_call.columns else [])].copy()
    preview_df.columns = (
        ["Name sent to agent ({{customer_name}})", "Phone to call"] +
        (["Birthday"] if "birthday" in df_to_call.columns else [])
    )
    st.dataframe(preview_df.reset_index(drop=True), use_container_width=True)

    # ── Call button ───────────────────────────────
    st.divider()
    if "PASTE" in agent_id_input:
        st.warning("⚠️ Please paste the Mia Birthday Agent ID in the sidebar before starting calls.")
    else:
        if st.button(f"🚀 Start Birthday Calls ({len(df_to_call)} customers)", type="primary"):
            st.session_state.calls = []  # fresh run

            headers = {
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            }

            progress = st.progress(0, text="Starting calls...")
            total = len(df_to_call)

            for i, (_, row) in enumerate(df_to_call.iterrows()):
                name   = str(row.get("customer_name", "")).strip() or "Customer"
                phone  = normalise_phone(row.get("customer_number", ""))

                payload = {
                    "agent_id": agent_id_input,
                    "recipient_phone_number": phone,
                    "user_data": {"customer_name": name}
                }

                call_id = None
                status  = "Failed"

                try:
                    resp = requests.post(f"{BOLNA_URL}/call", headers=headers, json=payload, timeout=15)
                    if resp.ok:
                        call_id = resp.json().get("id")
                        status  = "Initiated"
                        st.write(f"✅ **{name}** ({phone}) — `customer_name` sent as: **`{name}`**")
                    else:
                        st.error(f"❌ {name} ({phone}): {resp.status_code} — {resp.text}")
                except Exception as e:
                    st.error(f"❌ {name}: {e}")

                st.session_state.calls.append({
                    "Name":       name,
                    "Phone":      phone,
                    "Call ID":    call_id or "—",
                    "Status":     status,
                    "Start Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "End Time":   "—",
                    "Duration":   "—",
                    "Transcript": None,
                    "Recording":  None,
                })

                pct = (i + 1) / total
                progress.progress(pct, text=f"Called {i+1}/{total} — {name} ({phone}) → {{{{customer_name}}}} = '{name}'")

                if i < total - 1:
                    import time
                    time.sleep(delay_sec)

            progress.empty()
            st.success(f"✅ All {total} birthday calls initiated!")

# ─────────────────────────────────────────────
# REFRESH & DASHBOARD
# ─────────────────────────────────────────────
if st.session_state.calls:
    st.divider()

    col_r, col_dl = st.columns([1, 1])
    with col_r:
        if st.button("🔁 Refresh Call Status"):
            headers = {"Authorization": f"Bearer {API_KEY}"}
            for call in st.session_state.calls:
                cid = call["Call ID"]
                if cid == "—" or call["Status"] == "Completed":
                    continue
                try:
                    res = requests.get(f"{BOLNA_URL}/executions/{cid}", headers=headers, timeout=15)
                    if res.ok:
                        data = res.json()
                        s = data.get("status", "")
                        call["Status"] = s.capitalize()
                        if s.lower() == "completed":
                            tel = data.get("telephony_data", {}) or {}
                            call["End Time"]  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            call["Duration"]  = str(tel.get("duration", "—")) + "s"
                            call["Transcript"] = data.get("transcript")
                            call["Recording"]  = tel.get("recording_url")
                except Exception:
                    pass
            st.success("Status refreshed.")

    # Download results
    with col_dl:
        summary_rows = []
        for c in st.session_state.calls:
            summary_rows.append({
                "Name":         c["Name"],
                "Phone":        c["Phone"],
                "Status":       c["Status"],
                "Start Time":   c["Start Time"],
                "End Time":     c["End Time"],
                "Duration":     c["Duration"],
                "Has Transcript": "Yes" if c.get("Transcript") else "No",
            })
        result_df = pd.DataFrame(summary_rows)
        buf = io.BytesIO()
        result_df.to_excel(buf, index=False)
        st.download_button(
            "📥 Download Call Report",
            data=buf.getvalue(),
            file_name=f"mia_birthday_calls_{datetime.today().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    st.subheader("📊 Call Dashboard")

    # Summary metrics
    total   = len(st.session_state.calls)
    done    = sum(1 for c in st.session_state.calls if c["Status"] == "Completed")
    init    = sum(1 for c in st.session_state.calls if c["Status"] == "Initiated")
    failed  = sum(1 for c in st.session_state.calls if c["Status"] == "Failed")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total",     total)
    m2.metric("Initiated", init)
    m3.metric("Completed", done)
    m4.metric("Failed",    failed)

    st.divider()

    # Table
    display_rows = []
    for c in st.session_state.calls:
        display_rows.append({
            "Name":       c["Name"],
            "Phone":      c["Phone"],
            "Status":     c["Status"],
            "Start Time": c["Start Time"],
            "End Time":   c["End Time"],
            "Duration":   c["Duration"],
            "Transcript": "✅" if c.get("Transcript") else "❌",
            "Recording":  "✅" if c.get("Recording") else "❌",
        })
    st.dataframe(pd.DataFrame(display_rows), use_container_width=True)

    # Transcripts
    for call in st.session_state.calls:
        if call.get("Transcript") or call.get("Recording"):
            with st.expander(f"📞 {call['Name']} — {call['Phone']}"):
                if call.get("Transcript"):
                    st.markdown("**Transcript:**")
                    st.text(call["Transcript"])
                    st.download_button(
                        "📄 Download Transcript",
                        data=call["Transcript"],
                        file_name=f"{call['Call ID']}_transcript.txt",
                        key=f"tr_{call['Call ID']}"
                    )
                if call.get("Recording"):
                    st.markdown(f"**Recording:** [Open Recording]({call['Recording']})")
