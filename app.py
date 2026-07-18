import json
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from fhir.resources.observation import Observation

app = Flask(__name__)
MOCK_EHR_ENDPOINT = []

def transform_to_fhir(patient_id, vital_type, value, unit, code):
    """Transforms raw device telemetry into a compliant HL7 FHIR Observation resource."""
    observation_dict = {
        "resourceType": "Observation",
        "status": "final",
        "category": [{"coding": [{"system": "http://hl7.org", "code": "vital-signs", "display": "Vital Signs"}]}],
        "code": {"coding": [{"system": "http://loinc.org", "code": code, "display": vital_type}]},
        "subject": {"reference": f"Patient/{patient_id}"},
        "effectiveDateTime": datetime.now(timezone.utc).isoformat(),
        "valueQuantity": {"value": float(value), "unit": unit, "system": "http://unitsofmeasure.org", "code": unit}
    }
    fhir_observation = Observation.model_validate(observation_dict)
    return fhir_observation.model_dump()

@app.route('/api/telemetry', methods=['POST'])
def receive_telemetry():
    data = request.json
    if not data:
        return jsonify({"error": "Missing payload"}), 400
    try:
        fhir_payload = transform_to_fhir(
            data.get("patient_id", "PT-99211"),
            data.get("vital_type"),
            data.get("value"),
            data.get("unit"),
            data.get("loinc_code")
        )
        MOCK_EHR_ENDPOINT.append(fhir_payload)
        return jsonify({"status": "Transmitted", "ehr_records_count": len(MOCK_EHR_ENDPOINT)}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ehr/records', methods=['GET'])
def get_ehr_records():
    return jsonify(MOCK_EHR_ENDPOINT), 200

if __name__ == '__main__':
    app.run(port=5000, debug=True)
