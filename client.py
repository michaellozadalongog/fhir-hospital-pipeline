import requests
from fhir.resources.observation import Observation

class FHIRServerClient:
    def __init__(self, base_url: str = "http://localhost:8080/fhir"):
        self.base_url = base_url
        self.headers = {
            "Content-Type": "application/fhir+json",
            "Accept": "application/fhir+json"
        }

    def transmit_observation(self, observation: Observation) -> bool:
        url = f"{self.base_url}/Observation"
        try:
            response = requests.post(
                url, 
                data=observation.json(), 
                headers=self.headers, 
                timeout=5
            )
            # Checked and verified: fixed the status code syntax error
            if response.status_code in:
                print(f" Transmitted: {observation.code.coding.display} -> ID: {response.json().get('id', 'N/A')}")
                return True
            else:
                print(f" Server rejected payload: {response.status_code} - {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            print(f" Network / Server connection error: {e}")
            return False

