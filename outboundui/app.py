import os
import re
import base64
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file
import requests
from datetime import datetime
from openpyxl import Workbook, load_workbook
from azure.storage.blob import BlobServiceClient
import uuid

app = Flask(__name__)

# Bolna.ai config
API_KEY = os.environ.get("BOLNA_API_KEY", "bn-f12c8f4385104148ae330b2687e1e25f")
AGENT_ID = os.environ.get("BOLNA_AGENT_ID", "e0166cb5-b59d-4a1a-8eab-65a579db8adc")
BOLNA_API_BASE = "https://api.bolna.ai"

# Azure Computer Vision config
AZURE_CV_KEY = os.environ.get("AZURE_CV_KEY", "")
AZURE_CV_ENDPOINT = os.environ.get(
    "AZURE_CV_ENDPOINT", "https://centralindia.api.cognitive.microsoft.com"
)

# Azure Blob Storage config
AZURE_STORAGE_CONNECTION_STRING = os.environ.get("AZURE_STORAGE_CONNECTION_STRING", "")
BLOB_CONTAINER_NAME = "visitingcards"

# On Azure App Service, /home is persistent storage; locally use app directory
# Azure sets WEBSITE_INSTANCE_ID environment variable
if os.environ.get("WEBSITE_INSTANCE_ID"):
    CONTACTS_DIR = "/home/data"
    os.makedirs(CONTACTS_DIR, exist_ok=True)
else:
    CONTACTS_DIR = os.path.dirname(os.path.abspath(__file__))
CONTACTS_FILE = os.path.join(CONTACTS_DIR, "contacts.xlsx")


def _ensure_contacts_file():
    if not os.path.exists(CONTACTS_FILE):
        wb = Workbook()
        ws = wb.active
        ws.title = "Contacts"
        ws.append(["Name", "Phone", "Email", "Scanned At", "Call Status", "Card Image URL"])
        wb.save(CONTACTS_FILE)


def _save_contact(name, phone, email, call_status="Pending", image_url=""):
    _ensure_contacts_file()
    wb = load_workbook(CONTACTS_FILE)
    ws = wb.active
    ws.append([name, phone, email, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), call_status, image_url])
    wb.save(CONTACTS_FILE)


def _upload_card_image(image_base64):
    """Upload visiting card image to Azure Blob Storage and return URL."""
    try:
        # Remove data URL prefix if present
        if "," in image_base64:
            image_base64 = image_base64.split(",", 1)[1]

        image_bytes = base64.b64decode(image_base64)
        blob_name = f"card_{uuid.uuid4().hex}.jpg"

        blob_service_client = BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING)
        blob_client = blob_service_client.get_blob_client(container=BLOB_CONTAINER_NAME, blob=blob_name)

        blob_client.upload_blob(image_bytes, overwrite=True, content_settings={"content_type": "image/jpeg"})

        # Return public URL
        return blob_client.url
    except Exception as e:
        print(f"Error uploading image to blob storage: {e}")
        return ""


def _parse_card_text(lines):
    """Extract name, phone, email from OCR text lines."""
    phones = []
    emails = []
    name_candidates = []

    # Common non-name keywords to skip
    skip_keywords = {
        "pvt", "ltd", "llp", "inc", "corp", "limited", "private", "company",
        "solutions", "technologies", "services", "consulting", "india",
        "address", "website", "www", "http", "fax", "tel", "mob", "ph",
        "office", "floor", "road", "street", "sector", "block", "plot",
        "pin", "zip", "city", "state", "country",
        "manager", "director", "engineer", "developer", "analyst", "lead",
        "head", "vp", "ceo", "cto", "cfo", "coo", "founder", "partner",
        "executive", "officer", "president", "chairman", "consultant",
        "senior", "junior", "associate", "assistant", "specialist",
    }

    phone_pattern = re.compile(
        r'(?:\+?\d{1,3}[\s\-.]?)?\(?\d{2,5}\)?[\s\-.]?\d{3,5}[\s\-.]?\d{3,5}'
    )
    email_pattern = re.compile(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}')

    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue

        # Extract emails
        found_emails = email_pattern.findall(line_clean)
        if found_emails:
            emails.extend(found_emails)
            continue

        # Extract phones
        found_phones = phone_pattern.findall(line_clean)
        if found_phones:
            for p in found_phones:
                digits = re.sub(r'\D', '', p)
                if 10 <= len(digits) <= 13:
                    phones.append(p.strip())
            # If the line is mostly a phone number, skip it as name candidate
            remaining = phone_pattern.sub('', line_clean).strip(' :-|/')
            if len(remaining) < 4:
                continue
            line_clean = remaining

        # Check if line could be a name
        lower = line_clean.lower()
        # Skip lines with too many skip keywords
        words = lower.split()
        if any(kw in words for kw in skip_keywords):
            continue
        # Skip lines with special characters typical of addresses/urls
        if any(c in line_clean for c in ['@', 'www', 'http', '.com', '.in', '.org']):
            continue
        # A name is typically 2-4 words, all alpha
        alpha_words = [w for w in line_clean.split() if w.replace('.', '').replace(',', '').isalpha()]
        if 1 <= len(alpha_words) <= 5 and len(line_clean) < 40:
            name_candidates.append(line_clean)

    # Pick best results
    name = name_candidates[0] if name_candidates else ""
    phone = phones[0] if phones else ""
    email = emails[0] if emails else ""

    # Clean phone: ensure country code
    if phone:
        digits = re.sub(r'\D', '', phone)
        if len(digits) == 10:
            phone = "+91" + digits
        elif not phone.startswith("+"):
            phone = "+" + digits

    return name, phone, email


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/scan-card", methods=["POST"])
def scan_card():
    data = request.json
    image_b64 = data.get("image", "")

    if not image_b64:
        return jsonify({"error": "No image provided"}), 400

    # Remove data URL prefix if present
    if "," in image_b64:
        image_b64 = image_b64.split(",", 1)[1]

    image_bytes = base64.b64decode(image_b64)

    # Call Azure Computer Vision OCR
    url = f"{AZURE_CV_ENDPOINT}/computervision/imageanalysis:analyze?features=read&api-version=2024-02-01"
    headers = {
        "Ocp-Apim-Subscription-Key": AZURE_CV_KEY,
        "Content-Type": "application/octet-stream",
    }

    try:
        resp = requests.post(url, headers=headers, data=image_bytes, timeout=30)
        if not resp.ok:
            return jsonify({"error": f"Azure Vision API error: {resp.status_code} - {resp.text}"}), 500

        result = resp.json()
        # Extract text lines from the response
        lines = []
        read_result = result.get("readResult", {})
        for block in read_result.get("blocks", []):
            for line_obj in block.get("lines", []):
                lines.append(line_obj.get("text", ""))

        name, phone, email = _parse_card_text(lines)

        # Upload image to blob storage
        image_url = _upload_card_image(data.get("image", ""))

        # Save to Excel
        if name or phone or email:
            _save_contact(name, phone, email, call_status="Pending", image_url=image_url)

        return jsonify({
            "success": True,
            "name": name,
            "phone": phone,
            "email": email,
            "image_url": image_url,
            "raw_lines": lines,
        })

    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/contacts")
def get_contacts():
    _ensure_contacts_file()
    wb = load_workbook(CONTACTS_FILE)
    ws = wb.active
    contacts = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] or row[1] or row[2]:
            contacts.append({
                "name": row[0] or "",
                "phone": row[1] or "",
                "email": row[2] or "",
                "scanned_at": row[3] or "",
                "call_status": row[4] or "",
                "image_url": row[5] if len(row) > 5 else "",
            })
    return jsonify(contacts)


@app.route("/api/contacts/download")
def download_contacts():
    _ensure_contacts_file()
    return send_file(CONTACTS_FILE, as_attachment=True, download_name="rlai_summit_contacts.xlsx")


@app.route("/api/call", methods=["POST"])
def make_call():
    data = request.json
    phone = data.get("phone", "").strip()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()

    if not phone or not name:
        return jsonify({"error": "Phone number and name are required"}), 400

    if not phone.startswith("+"):
        phone = f"+{phone}"

    # Allow frontend to pass a specific agent_id; fall back to env/default
    agent_id = data.get("agent_id", "").strip() or AGENT_ID

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "agent_id": agent_id,
        "recipient_phone_number": phone,
        "user_data": {"customer_name": name},
    }

    try:
        resp = requests.post(f"{BOLNA_API_BASE}/call", headers=headers, json=payload, timeout=15)
        if resp.ok:
            call_id = resp.json().get("id")

            # Save contact to Excel
            _save_contact(name, phone, email, call_status="Called")

            return jsonify({
                "success": True,
                "call_id": call_id,
                "status": "Initiated",
                "start_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })
        else:
            return jsonify({"error": f"API error: {resp.status_code} - {resp.text}"}), resp.status_code
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/call/<call_id>/status")
def call_status(call_id):
    headers = {"Authorization": f"Bearer {API_KEY}"}
    try:
        resp = requests.get(f"{BOLNA_API_BASE}/executions/{call_id}", headers=headers, timeout=15)
        if resp.ok:
            data = resp.json()
            result = {
                "status": data.get("status", "unknown").capitalize(),
                "transcript": data.get("transcript"),
            }
            telephony = data.get("telephony_data", {})
            if telephony:
                result["recording_url"] = telephony.get("recording_url")
                result["duration"] = telephony.get("duration")
                result["ended_by"] = telephony.get("ended_by")
            return jsonify(result)
        else:
            return jsonify({"error": f"Status check failed: {resp.status_code}"}), resp.status_code
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5050)
