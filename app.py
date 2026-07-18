import json
import time
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from fhir.resources.observation import Observation

app = Flask(__name__)

# Mock EHR Database to simulate hospital ingestion (Epic/Cerner style)
MOCK_EHR_ENDPOINT = []

def transform_to_fhir(patient_id, vital_type, value, unit, code):
    """Transforms raw device telemetry into a compliant HL7 FHIR Observation resource."""
    observation_dict = {
        "resourceType": "Observation",
        "status": "final",
        "category": [
            {
                "coding": [
                    {
                        "system": "http://hl7.org",
                        "code": "vital-signs",
                        "display": "Vital Signs"
                    }
                ]
            }
        ],
        "code": {
            "coding": [
                {
                    "system": "http://loinc.org",
                    "code": code,
                    "display": vital_type
                }
            ]
        },
        "subject": {
            "reference": f"Patient/{patient_id}"
        },
        "effectiveDateTime": datetime.now(timezone.utc).isoformat(),
        "valueQuantity": {
            "value": float(value),
            "unit": unit,
            "system": "http://unitsofmeasure.org",
            "code": unit
        }
    }
    # Validate structure using fhir.resources schema enforcement
    fhir_observation = Observation.model_validate(observation_dict)
    return fhir_observation.model_dump()

@app.route('/api/telemetry', methods=['POST'])
def receive_telemetry():
    """Endpoint representing the local Medical Device Integration (MDI) gateway."""
    data = request.json
    if not data:
        return jsonify({"error": "Missing payload"}), 400
        
    try:
        # 1. Ingest raw streaming telemetry from bedside device
        patient_id = data.get("patient_id", "PT-99211")
        vital_type = data.get("vital_type")
        value = data.get("value")
        unit = data.get("unit")
        loinc_code = data.get("loinc_code")
        
        # 2. Transform raw data into HL7 FHIR standard format
        fhir_payload = transform_to_fhir(patient_id, vital_type, value, unit, loinc_code)
        
        # 3. Simulate secure transmission to the central hospital EHR
        MOCK_EHR_ENDPOINT.append(fhir_payload)
        
        print(f"\n[HL7/FHIR PIPELINE INGESTION] successfully pushed to EHR:")
        print(json.dumps(fhir_payload, indent=2))
        
        return jsonify({
            "status": "Transmitted", 
            "fhir_id": fhir_payload.get("id"),
            "ehr_records_count": len(MOCK_EHR_ENDPOINT)
        }), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ehr/records', methods=['GET'])
def get_ehr_records():
    """Endpoint to inspect logs inside our mock hospital database."""
    return jsonify(MOCK_EHR_ENDPOINT), 200

if __name__ == '__main__':
    print("Hospital Interoperability Server running on port 5000...")
    app.run(port=5000, debug=True)
