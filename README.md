# HL7/FHIR Live Hospital Interoperability Pipeline

An active medical data pipeline that simulates live patient bedside telemetry and transforms raw device data streams into fully compliant HL7 FHIR (Fast Healthcare Interoperability Resources) v4 Observation resources. This repository features a centralized automation dashboard interface built specifically for clinical engineering validation.

## 🏥 Purpose & Clinical Value
In modern healthcare systems, individual medical hardware cannot exist as operational silos. Devices must stream telemetry data into a central Electronic Health Record (EHR) database (such as Epic or Cerner). 

This project simulates a **Medical Device Integration (MDI)** gateway. It handles raw continuous telemetry ingestion, structural data translation via strict schema validation, and secure transmission protocols to safeguard patient records. This pipeline directly mirrors enterprise clinical engineering networks utilized by healthcare networks like *The Queen's Medical Center*.

---

## 🛠️ System Architecture & Stack

### Core Components
* **`app.py`**: The core interoperability microservice gateway running an asynchronous Flask cluster on port `5000`. It enforces strict HL7 FHIR data standards using schema validation models.
* **`src/client.py`**: The edge device emulation engine which mimics local bedside patient monitors streaming biometric vital data logs.
* **`dashboard.py`**: A centralized, asynchronous desktop GUI built with Python Tkinter. It gives biomedical technicians full runtime operational control to spin up servers, inject mock telemetry packages, and evaluate incoming nested JSON strings.

### Engineering Stack
* **Language:** Python 3
* **Validation Schema:** `fhir.resources` (Enforces official HL7 FHIR baseline structures)
* **Backend Framework:** `Flask` (RESTful microservice routing)
* **Client Networking:** `Requests` (Simulated HTTP POST pipeline transmission)
* **GUI Engine:** `Tkinter` + `Threading` (Thread-isolated async UI logging)

---

## 🚀 Local Installation & Setup Guide

Follow these sequential steps in your terminal to set up and run the system locally on your machine.

### 1. Clone the Workspace
Move into your working directory and download your specific repository assets:
```bash
git clone https://github.com
cd fhir-hospital-pipeline
```

### 2. Configure Your Isolated Workspace
To prevent dependency conflicts with your operating system, initialize a local virtual environment workspace:
```bash
python3 -m venv venv
source venv/bin/activate
```
*(Your terminal prompt should now display `(venv)` at the front of the command line).*

### 3. Install System Requirements
Upgrade package managers and install your project dependencies directly:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 🎮 How to Run the Interoperability Suite

With your virtual environment active, run the dedicated dashboard controller script:
```bash
python3 dashboard.py
```

### Operating the Dashboard:
1. Click **"Start FHIR Server (Port 5000)"** to boot up the REST API engine.
2. Click **"Trigger Patient Telemetry"** to initiate streaming endpoints.
3. Observe the scrolling log feed to view real-time, syntactically verified FHIR Observation JSON objects containing automated timestamps, Patient IDs, LOINC codes, and system telemetry values.

---

## 📂 Repository Blueprint
```text
fhir-hospital-pipeline/
├── app.py                # Central Flask Gateway & FHIR Validator
├── dashboard.py          # Standalone Automation Dashboard GUI 
├── requirements.txt      # System Dependency Manifest
├── venv/                 # Local Virtual Environment Files
├── src/
│   └── client.py         # Bedside Patient Telemetry Emulator
├── data/                 # Raw Telemetry Cache Storage
└── tests/                # System Validation Testing Scripts
```
