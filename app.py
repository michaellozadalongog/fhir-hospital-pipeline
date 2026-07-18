import json
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from fhir.resources.observation import Observation

app = Flask(__name__)

# Core hospital central EHR logging memory arrays
MOCK_EHR_ENDPOINT = []

def transform_to_fhir(patient_id, vital_type, value, unit, code):
    """Transforms raw incoming device telemetry into standard validated HL7 FHIR JSON objects."""
    observation_dict = {
        "resourceType": "Observation",
        "status": "final",
        "category": [{
            "coding": [{
                "system": "http://hl7.org",
                "code": "vital-signs",
                "display": "Vital Signs"
            }]
        }],
        "code": {
            "coding": [{
                "system": "http://loinc.org",
                "code": code,
                "display": vital_type
            }]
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
    # Enforce strict data schema validation rules instantly
    fhir_observation = Observation.model_validate(observation_dict)
    return fhir_observation.model_dump()

@app.route('/api/telemetry', methods=['POST'])
def receive_telemetry():
    """Main ingestion point handling background payloads coming from Edge AI camera apps."""
    data = request.json
    if not data:
        return jsonify({"error": "Missing clinical payload"}), 400
        
    try:
        patient_id = data.get("patient_id", "PT-OAHU-96801")
        vital_type = data.get("vital_type", "Heart Rate Integration")
        value = data.get("value", 72.0)
        unit = data.get("unit", "bpm")
        loinc_code = data.get("loinc_code", "8867-4")
        
        fhir_payload = transform_to_fhir(patient_id, vital_type, value, unit, loinc_code)
        MOCK_EHR_ENDPOINT.append(fhir_payload)
        
        print(f"\n[KAPOLEI BIOFORGE EHR INTERACT] Successful Ingestion (Record #{len(MOCK_EHR_ENDPOINT)}):")
        print(f"  Patient: {patient_id} | Vital Rate: {value} {unit}")
        
        return jsonify({
            "status": "Transmitted Successfully",
            "ehr_total_records": len(MOCK_EHR_ENDPOINT)
        }), 201
        
    except Exception as e:
        print(f"[CRITICAL GATEWAY ERROR] Data parsing broken: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/ehr/records', methods=['GET'])
def get_ehr_records():
    return jsonify(MOCK_EHR_ENDPOINT), 200

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  KAPOLEI BIOFORGE INTEROPERABILITY PIPELINE ONLINE")
    print("  Listening on network socket: http://0.0.0")
    print("="*60 + "\n")
    
    # Force auto-reloaders completely OFF to completely unblock network bindings
    app.run(host='0.0.0.0', port=8080, debug=False, use_reloader=False)



