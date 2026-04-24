#!/usr/bin/env python3
"""
MCPDischarge Web Dashboard
Simple HTTP server with builtin library - no additional dependencies
"""

import json
import sys
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading

# Add src to path
SRC = Path(__file__).parent / "src"
sys.path.insert(0, str(SRC / "servers"))
sys.path.insert(0, str(SRC / "agents"))

from discharge_agent import DischargeCoordinationAgent

PATIENTS = {
    "PAT-001": {"name": "Arjun Mehta", "age": 67, "condition": "Heart Failure (HFrEF)", "ward": "Cardiology"},
    "PAT-002": {"name": "Fatima Sheikh", "age": 68, "condition": "Acute Kidney Injury", "ward": "Nephrology"},
    "PAT-003": {"name": "Meera Krishnan", "age": 48, "condition": "Rheumatoid Arthritis", "ward": "Rheumatology"},
    "PAT-004": {"name": "Vinod Rao", "age": 65, "condition": "Cardiac Amyloidosis", "ward": "Cardiology"},
    "PAT-005": {"name": "Sanjay Patel", "age": 62, "condition": "Lung Cancer (NSCLC)", "ward": "Oncology"},
    "PAT-006": {"name": "Sunita Rao", "age": 38, "condition": "Multiple Sclerosis", "ward": "Neurology"},
}

class DashboardHandler(SimpleHTTPRequestHandler):
    """Handle dashboard requests"""

    def do_GET(self):
        """Handle GET requests"""
        path = urlparse(self.path).path

        if path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(self.get_html().encode())
        elif path == '/api/patients':
            self.send_json_response(PATIENTS)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        """Handle POST requests"""
        path = urlparse(self.path).path

        if path.startswith('/api/discharge/'):
            patient_id = path.split('/')[-1]

            try:
                agent = DischargeCoordinationAgent()
                result = agent.orchestrate_discharge(patient_id)
                self.send_json_response({"success": True, "data": result})
            except Exception as e:
                self.send_json_response({"success": False, "error": str(e)}, 500)
        else:
            self.send_response(404)
            self.end_headers()

    def send_json_response(self, data, status=200):
        """Send JSON response"""
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def get_html(self):
        """Return HTML dashboard"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MCPDischarge - Hospital Discharge System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            color: #333;
            min-height: 100vh;
        }

        .navbar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px 20px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
            margin-bottom: 30px;
        }

        .navbar h1 {
            font-size: 32px;
            letter-spacing: 1px;
            margin-bottom: 5px;
        }

        .navbar p {
            font-size: 14px;
            opacity: 0.9;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 0 20px 40px;
        }

        .grid {
            display: grid;
            grid-template-columns: 350px 1fr;
            gap: 25px;
        }

        .card {
            background: white;
            border-radius: 12px;
            padding: 25px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            border: 1px solid rgba(0,0,0,0.05);
        }

        .card h2 {
            color: #667eea;
            margin-bottom: 20px;
            font-size: 18px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .patient-list {
            list-style: none;
        }

        .patient-item {
            padding: 14px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            margin-bottom: 10px;
            cursor: pointer;
            transition: all 0.3s ease;
            background: white;
        }

        .patient-item:hover {
            border-color: #667eea;
            background: #f8faff;
            transform: translateX(4px);
        }

        .patient-item.active {
            border-color: #667eea;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }

        .patient-name {
            font-weight: 600;
            font-size: 14px;
            margin-bottom: 4px;
        }

        .patient-info {
            font-size: 12px;
            opacity: 0.75;
        }

        .button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 14px 24px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            margin-top: 20px;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
        }

        .button:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(102, 126, 234, 0.35);
        }

        .button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .results {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        .result-section {
            background: white;
            padding: 18px;
            border-radius: 10px;
            border: 1px solid #e8e8e8;
        }

        .result-section h3 {
            color: #667eea;
            font-size: 13px;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            font-weight: 600;
        }

        .result-content {
            font-size: 13px;
            line-height: 1.6;
        }

        .metric {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #f0f0f0;
        }

        .metric:last-child {
            border-bottom: none;
        }

        .metric-label {
            font-weight: 500;
            color: #666;
        }

        .metric-value {
            color: #667eea;
            font-weight: 600;
        }

        .alert-success {
            background: #e8f5e9;
            color: #2e7d32;
            padding: 12px;
            border-left: 4px solid #4caf50;
            margin-bottom: 12px;
            border-radius: 6px;
            font-size: 13px;
        }

        .alert-warning {
            background: #fff3cd;
            color: #856404;
            padding: 12px;
            border-left: 4px solid #ffc107;
            margin-bottom: 12px;
            border-radius: 6px;
            font-size: 13px;
        }

        .alert-error {
            background: #ffebee;
            color: #c62828;
            padding: 12px;
            border-left: 4px solid #f44336;
            margin-bottom: 12px;
            border-radius: 6px;
            font-size: 13px;
        }

        .drug-item {
            background: #f9f9f9;
            padding: 10px;
            border: 1px solid #e0e0e0;
            border-radius: 6px;
            margin-bottom: 8px;
            font-size: 13px;
        }

        .drug-name {
            font-weight: 600;
            color: #333;
            margin-bottom: 4px;
        }

        .drug-dose {
            color: #666;
            font-size: 12px;
            margin-bottom: 6px;
        }

        .drug-status {
            display: inline-block;
            font-size: 11px;
            padding: 4px 10px;
            border-radius: 4px;
            font-weight: 500;
        }

        .drug-status.in-stock {
            background: #e8f5e9;
            color: #2e7d32;
        }

        .drug-status.alternative {
            background: #fff3cd;
            color: #856404;
        }

        .loading {
            text-align: center;
            color: #667eea;
            font-weight: 600;
            padding: 40px 20px;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 15px auto;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .placeholder {
            color: #999;
            text-align: center;
            padding: 50px 20px;
            font-size: 14px;
        }

        @media (max-width: 768px) {
            .grid {
                grid-template-columns: 1fr;
            }

            .navbar h1 {
                font-size: 24px;
            }
        }
    </style>
</head>
<body>
    <div class="navbar">
        <h1>🏥 MCPDischarge</h1>
        <p>Hospital Discharge Automation System</p>
    </div>

    <div class="container">
        <div class="grid">
            <!-- Left Panel: Patient Selection -->
            <div class="card">
                <h2>👤 Select Patient</h2>
                <ul class="patient-list" id="patientList"></ul>
                <button class="button" id="runButton" disabled>
                    ▶️ Run Discharge
                </button>
            </div>

            <!-- Right Panel: Results -->
            <div class="card">
                <h2>📋 Results</h2>
                <div id="resultsContainer">
                    <div class="placeholder">
                        Select a patient and click "Run Discharge" to begin
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let selectedPatient = null;
        const patients = {};

        // Load patients
        fetch('/api/patients')
            .then(r => r.json())
            .then(data => {
                Object.assign(patients, data);
                renderPatients();
            })
            .catch(e => console.error('Error loading patients:', e));

        function renderPatients() {
            const list = document.getElementById('patientList');
            list.innerHTML = '';

            Object.entries(patients).forEach(([id, info]) => {
                const item = document.createElement('li');
                item.className = 'patient-item';
                item.innerHTML = `
                    <div class="patient-name">${info.name}</div>
                    <div class="patient-info">${info.condition} • ${info.ward}</div>
                `;
                item.onclick = () => selectPatient(id, item);
                list.appendChild(item);
            });
        }

        function selectPatient(id, element) {
            selectedPatient = id;
            document.querySelectorAll('.patient-item').forEach(e => e.classList.remove('active'));
            element.classList.add('active');
            document.getElementById('runButton').disabled = false;
        }

        document.getElementById('runButton').onclick = runDischarge;

        async function runDischarge() {
            if (!selectedPatient) return;

            const container = document.getElementById('resultsContainer');
            container.innerHTML = `
                <div class="loading">
                    <div class="spinner"></div>
                    Running discharge process...
                </div>
            `;

            try {
                const response = await fetch(`/api/discharge/${selectedPatient}`, {
                    method: 'POST'
                });

                const result = await response.json();

                if (result.success) {
                    displayResults(result.data);
                } else {
                    container.innerHTML = `
                        <div class="alert-error">
                            ❌ Error: ${result.error}
                        </div>
                    `;
                }
            } catch (error) {
                container.innerHTML = `
                    <div class="alert-error">
                        ❌ Error: ${error.message}
                    </div>
                `;
            }
        }

        function displayResults(data) {
            const container = document.getElementById('resultsContainer');
            const results = document.createElement('div');
            results.className = 'results';

            // Status
            results.innerHTML += `
                <div class="alert-success">
                    ✅ Discharge completed successfully
                </div>
            `;

            // Key Metrics
            results.innerHTML += `
                <div class="result-section">
                    <h3>📊 Metrics</h3>
                    <div class="result-content">
                        <div class="metric">
                            <span class="metric-label">MCP Calls</span>
                            <span class="metric-value">${data.mcp_tool_calls_total}</span>
                        </div>
                        <div class="metric">
                            <span class="metric-label">Success Rate</span>
                            <span class="metric-value">${(data.tool_call_success_rate * 100).toFixed(0)}%</span>
                        </div>
                        <div class="metric">
                            <span class="metric-label">Latency</span>
                            <span class="metric-value">${data.total_latency_ms.toFixed(0)}ms</span>
                        </div>
                        <div class="metric">
                            <span class="metric-label">Medications</span>
                            <span class="metric-value">${data.medications_count}</span>
                        </div>
                    </div>
                </div>
            `;

            // Alerts
            if (data.alerts && data.alerts.length > 0) {
                results.innerHTML += `<div class="result-section"><h3>⚠️ Alerts</h3><div class="result-content">`;
                data.alerts.forEach(alert => {
                    const alertClass = alert.severity === 'HIGH' ? 'alert-error' : 'alert-warning';
                    results.innerHTML += `<div class="${alertClass}"><strong>${alert.type}</strong><br/>${alert.message}</div>`;
                });
                results.innerHTML += `</div></div>`;
            }

            // Medications
            if (data.pharmacy_check_results && data.pharmacy_check_results.length > 0) {
                results.innerHTML += `<div class="result-section"><h3>💊 Medications</h3><div class="result-content">`;
                data.pharmacy_check_results.forEach(med => {
                    const status = med.pharmacy_result.in_stock ? 'in-stock' : 'alternative';
                    const statusText = med.pharmacy_result.in_stock ? '✓ In Stock' : '⚠️ Alternative';
                    results.innerHTML += `
                        <div class="drug-item">
                            <div class="drug-name">${med.ehr_drug_name}</div>
                            <div class="drug-dose">${med.ehr_dose}</div>
                            <div class="drug-status ${status}">${statusText}</div>
                        </div>
                    `;
                });
                results.innerHTML += `</div></div>`;
            }

            // Invoice
            if (data.invoice) {
                results.innerHTML += `
                    <div class="result-section">
                        <h3>💰 Cost Summary</h3>
                        <div class="result-content">
                            <div class="metric">
                                <span class="metric-label">Total Cost</span>
                                <span class="metric-value">₹${data.invoice.subtotal_inr.toLocaleString()}</span>
                            </div>
                            <div class="metric">
                                <span class="metric-label">Insurance Covers</span>
                                <span class="metric-value">₹${data.invoice.insurance_covered_inr.toLocaleString()}</span>
                            </div>
                            <div class="metric">
                                <span class="metric-label">Patient Pays</span>
                                <span class="metric-value">₹${data.invoice.patient_liability_inr.toLocaleString()}</span>
                            </div>
                        </div>
                    </div>
                `;
            }

            // PHI Protection
            if (data.phi_blocked_fields) {
                results.innerHTML += `
                    <div class="result-section">
                        <h3>🔒 PHI Protection</h3>
                        <div class="result-content">
                            <strong>${data.phi_blocked_fields.length} fields protected:</strong><br/>
                            ${data.phi_blocked_fields.map(f => `✓ ${f}`).join('<br/>')}
                        </div>
                    </div>
                `;
            }

            container.innerHTML = '';
            container.appendChild(results);
        }
    </script>
</body>
</html>
        """

    def log_message(self, format, *args):
        """Suppress default logging"""
        pass


if __name__ == '__main__':
    port = 8080
    server = HTTPServer(('localhost', port), DashboardHandler)
    print(f"""
╔════════════════════════════════════════════════════════════════╗
║            🏥 MCPDischarge Web Dashboard                       ║
╚════════════════════════════════════════════════════════════════╝

✅ Server running at: http://localhost:{port}

Open your browser and go to: http://localhost:{port}

Choose a patient and click "Run Discharge" to see the system in action!

Press Ctrl+C to stop the server.
    """)
    server.serve_forever()
