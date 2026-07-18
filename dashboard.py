import tkinter as tk
from tkinter import messagebox, scrolledtext
import subprocess
import os
import sys
import threading
import time
import requests

class FHIRDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("HL7/FHIR Interoperability Suite")
        self.root.geometry("700x550")
        self.root.configure(bg="#1e1e2e")
        
        self.server_process = None
        
        # Header Label
        header = tk.Label(root, text="Hospital Interoperability EHR Pipeline", font=("Helvetica", 16, "bold"), fg="#cdd6f4", bg="#1e1e2e")
        header.pack(pady=15)
        
        # Control Frame
        ctrl_frame = tk.Frame(root, bg="#1e1e2e")
        ctrl_frame.pack(pady=10)
        
        self.btn_server = tk.Button(ctrl_frame, text="Start FHIR Server (Port 5000)", font=("Helvetica", 11, "bold"), bg="#a6e3a1", fg="black", width=25, command=self.toggle_server)
        self.btn_server.grid(row=0, column=0, padx=10, pady=5)
        
        self.btn_client = tk.Button(ctrl_frame, text="Trigger Patient Telemetry", font=("Helvetica", 11, "bold"), bg="#89b4fa", fg="black", width=25, command=self.run_client, state=tk.DISABLED)
        self.btn_client.grid(row=0, column=1, padx=10, pady=5)
        
        # Terminal Feed Log
        log_label = tk.Label(root, text="Live HL7 FHIR Transmission Logs (JSON):", font=("Helvetica", 11, "bold"), fg="#cdd6f4", bg="#1e1e2e")
        log_label.pack(anchor="w", padx=20, pady=(15, 2))
        
        self.log_display = scrolledtext.ScrolledText(root, width=80, height=20, font=("Courier", 10), bg="#11111b", fg="#a6e3a1", insertbackground="white")
        self.log_display.pack(padx=20, pady=5)
        
        # Poll Server for logs asynchronously
        self.running = True
        threading.Thread(target=self.poll_ehr_database, daemon=True).start()

    def toggle_server(self):
        if not self.server_process:
            try:
                python_bin = sys.executable
                self.server_process = subprocess.Popen([python_bin, "app.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                self.btn_server.config(text="Stop FHIR Server", bg="#f38ba8")
                self.btn_client.config(state=tk.NORMAL)
                self.log_write("[SYSTEM] HL7/FHIR Server microservice initialized on port 5000...\n")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to boot server: {str(e)}")
        else:
            self.server_process.terminate()
            self.server_process = None
            self.btn_server.config(text="Start FHIR Server (Port 5000)", bg="#a6e3a1")
            self.btn_client.config(state=tk.DISABLED)
            self.log_write("[SYSTEM] Server stopped safely.\n")

    def run_client(self):
        def task():
            try:
                python_bin = sys.executable
                self.log_write("[DEVICE] Bedside telemetry device streaming real-time vitals...\n")
                if os.path.exists("src/client.py"):
                    subprocess.run([python_bin, "src/client.py"])
                else:
                    # Fallback live stream payload injector if client.py is misconfigured
                    payload = {"patient_id": "PT-88312", "vital_type": "Heart Rate", "value": 78, "unit": "bpm", "loinc_code": "8867-4"}
                    requests.post("http://127.0.0", json=payload)
            except Exception as e:
                self.log_write(f"[ERROR] Telemetry push failed: {str(e)}\n")
        threading.Thread(target=task).start()

    def poll_ehr_database(self):
        last_count = 0
        while self.running:
            if self.server_process:
                try:
                    res = requests.get("http://127.0.0", timeout=1)
                    if res.status_code == 200:
                        records = res.json()
                        if len(records) > last_count:
                            for i in range(last_count, len(records)):
                                import json
                                self.log_write(f"\n[EHR INGESTION SUCCESS] New FHIR Observation Record:\n")
                                self.log_write(json.dumps(records[i], indent=2) + "\n")
                            last_count = len(records)
                except requests.RequestException:
                    pass
            time.sleep(1)

    def log_write(self, text):
        self.log_display.insert(tk.END, text)
        self.log_display.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = FHIRDashboard(root)
    root.protocol("WM_DELETE_WINDOW", lambda: [setattr(app, 'running', False), app.server_process.terminate() if app.server_process else None, root.destroy()])
    root.mainloop()
