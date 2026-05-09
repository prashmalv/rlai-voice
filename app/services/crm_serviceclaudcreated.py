from typing import Dict, Any
import requests

class CRMService:
    def __init__(self, crm_url: str, api_key: str):
        self.crm_url = crm_url
        self.api_key = api_key

    def get_customer(self, customer_id: str) -> Dict[str, Any]:
        response = requests.get(f"{self.crm_url}/customers/{customer_id}", headers={"Authorization": f"Bearer {self.api_key}"})
        response.raise_for_status()
        return response.json()

    def create_customer(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        response = requests.post(f"{self.crm_url}/customers", json=customer_data, headers={"Authorization": f"Bearer {self.api_key}"})
        response.raise_for_status()
        return response.json()

    def update_customer(self, customer_id: str, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        response = requests.put(f"{self.crm_url}/customers/{customer_id}", json=customer_data, headers={"Authorization": f"Bearer {self.api_key}"})
        response.raise_for_status()
        return response.json()

    def delete_customer(self, customer_id: str) -> None:
        response = requests.delete(f"{self.crm_url}/customers/{customer_id}", headers={"Authorization": f"Bearer {self.api_key}"})
        response.raise_for_status()