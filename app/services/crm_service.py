# crm_service.py
import os
import requests

class SalesforceConnector:
    def __init__(self, client_id=None, client_secret=None, username=None, password=None):
        self.client_id = client_id or os.getenv("SF_CLIENT_ID")
        self.client_secret = client_secret or os.getenv("SF_CLIENT_SECRET")
        self.username = username or os.getenv("SF_USERNAME")
        self.password = password or os.getenv("SF_PASSWORD")
        self.token = None
        self.instance_url = None
        self._authenticate()

    def _authenticate(self):
        url = "https://login.salesforce.com/services/oauth2/token"
        data = {
            "grant_type": "password",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "username": self.username,
            "password": self.password
        }
        resp = requests.post(url, data=data)
        resp.raise_for_status()
        j = resp.json()
        self.token = j["access_token"]
        self.instance_url = j["instance_url"]

    def create_task_or_log(self, caller, summary, call_sid):
        url = f"{self.instance_url}/services/data/v52.0/sobjects/Task"
        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        payload = {
            "Subject": "Call Log - RLAI",
            "Description": summary,
            "WhoId": caller,  # map as required
            "Status": "Completed"
        }
        resp = requests.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()

class ZohoConnector:
    def __init__(self, access_token=None):
        self.access_token = access_token or os.getenv("ZOHO_ACCESS_TOKEN")

    def create_activity(self, module="Leads", record_id=None, summary=""):
        url = f"https://www.zohoapis.com/crm/v2/{module}/{record_id}/actions/notes"
        headers = {"Authorization": f"Zoho-oauthtoken {self.access_token}"}
        payload = {"data":[{"Note_Title":"Call Log","Note_Content": summary}]}
        resp = requests.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()
