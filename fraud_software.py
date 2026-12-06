import csv
import io
import json
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

DEFAULT_CSV = """ID,Timestamp,Employee,Department,Amount
TXN101,2026-12-01 10:15,Amit Sharma,Sales,8500
TXN102,2026-12-01 14:30,Neha Verma,IT,24000
TXN103,2026-12-01 14:30,Neha Verma,IT,24000
TXN104,2026-12-02 02:18,Rohit Negi,Operations,32500
TXN105,2026-12-03 16:10,Priya Rawat,Procurement,49500
TXN106,2026-12-03 16:19,Priya Rawat,Procurement,49000
TXN107,2026-12-04 11:05,Karan Joshi,Finance,15000
TXN108,2026-12-04 23:45,Vikram Bisht,Logistics,68000
TXN109,2026-12-05 15:20,Anjali Mehra,Marketing,19200
TXN110,2026-12-05 15:20,Anjali Mehra,Marketing,19200
"""

def analyze_csv(csv_text):
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    seen = set()
    rows = []
    dept_exposure = {}
    total_amount = 0.0
    flagged_amount = 0.0
    flagged_count = 0

    for row in reader:
        txn_id = row.get("ID", "N/A").strip()
        ts = row.get("Timestamp", "").strip()
        emp = row.get("Employee", "Unknown").strip()
        dept = row.get("Department", "General").strip()
        try:
            amt = float(row.get("Amount", 0))
        except ValueError:
            amt = 0.0

        total_amount += amt
        reasons = []
        severity = "CLEAN"

        key = (ts, emp, dept, amt)
        if key in seen:
            reasons.append("DUPLICATE INVOICE")
            severity = "HIGH"
        seen.add(key)

        try:
            dt = datetime.strptime(ts, "%Y-%m-%d %H:%M")
            if dt.hour < 6 or dt.hour >= 22:
                reasons.append("OFF-HOUR APPROVAL (10PM-6AM)")
                severity = "HIGH"
        except ValueError:
            pass

        if 45000 <= amt < 50000:
            reasons.append("THRESHOLD SPLITTING (<50K LIMIT)")
            severity = "CRITICAL"
        elif amt >= 60000:
            reasons.append("HIGH-VALUE SPIKE (>60K)")
            if severity == "CLEAN":
                severity = "MEDIUM"

        if reasons:
            flagged_count += 1
            flagged_amount += amt
            dept_exposure[dept] = dept_exposure.get(dept, 0.0) + amt

        rows.append({
            "id": txn_id,
            "ts": ts,
            "emp": emp,
            "dept": dept,
            "amt": amt,
            "severity": severity,
            "reasons": " + ".join(reasons) if reasons else "Verified Clean"
        })

    risk_score = min(100, round((flagged_amount / total_amount * 100) * 1.4, 1)) if total_amount else 0
    return {
        "total_txns": len(rows),
        "flagged_count": flagged_count,
        "total_amount": total_amount,
        "flagged_amount": flagged_amount,
        "risk_score": risk_score,
        "dept_exposure": dept_exposure,
        "rows": rows
    }

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>RONAK QUANT v2.0 | Forensic Fraud Detection Engine</title>
<style>
  body { font-family: 'Segoe UI', sans-serif; background: #0b0f19; color: #e2e8f0; margin: 0; padding: 24px; }
  .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1e293b; padding-bottom: 16px; margin-bottom: 24px; flex-wrap: wrap; gap: 12px; }
  .title { font-size: 24px; font-weight: 800; color: #38bdf8; letter-spacing: 0.5px; }
  .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
  .card { background: #111827; border: 1px solid #1f2937; border-radius: 10px; padding: 18px; }
  .card-label { font-size: 12px; color: #94a3b8; text-transform: uppercase; }
  .card-val { font-size: 26px; font-weight: 800; margin-top: 6px; color: #f8fafc; }
  .danger { color: #f87171; }
  .warn { color: #fbbf24; }
  .panel { background: #111827; border: 1px solid #1f2937; border-radius: 10px; padding: 20px; margin-bottom: 24px; }
  .bar-row { display: flex; align-items: center; margin: 10px 0; }
  .bar-label { width: 140px; font-size: 14px; font-weight: 600; }
  .bar-track { flex: 1; background: #1e293b; height: 18px; border-radius: 6px; overflow: hidden; margin: 0 12px; }
  .bar-fill { height: 100%; background: linear-gradient(90deg, #ef4444, #f97316); }
  .toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; flex-wrap: wrap; gap: 10px; }
  .controls { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
  input[type="file"], input[type="text"], select { background: #1e293b; border: 1px solid #334155; padding: 8px 12px; border-radius: 6px; color: #f8fafc; font-size: 13px; }
  button { background: #0284c7; color: white; border: none; padding: 9px 16px; border-radius: 6px; font-weight: 700; cursor: pointer; font-size: 13px; }
  button:hover { background: #0369a1; }
  .btn-export { background: #059669; }
  .btn-export:hover { background: #047857; }
  .btn-print { background: #4f46e5; }
  .btn-print:hover { background: #4338ca; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th { text-align: left; padding: 12px; background: #1e293b; color: #94a3b8; }
  td { padding: 12px; border-bottom: 1px solid #1f2937; }
  .tag-CRITICAL { background: #7f1d1d; color: #fecaca; padding: 4px 8px; border-radius: 4px; font-weight: 700; font-size: 11px; }
  .tag-HIGH { background: #9a3412; color: #fed7aa; padding: 4px 8px; border-radius: 4px; font-weight: 700; font-size: 11px; }
  .tag-MEDIUM { background: #854d0e; color: #fef08a; padding: 4px 8px; border-radius: 4px; font-weight: 700; font-size: 11px; }
  .tag-CLEAN { background: #064e3b; color: #a7f3d0; padding: 4px 8px; border-radius: 4px; font-weight: 700; font-size: 11px; }
  @media print {
    body { background: #ffffff; color: #000000; }
    .controls { display: none !important; }
    .card, .panel { border: 1px solid #ccc; background: #fff; }
  }
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">RONAK QUANT v2.0 // FORENSIC FRAUD DETECTION ENGINE</div>
      <div style="color:#94a3b8; font-size:13px; margin-top:4px;">Real-Time Corporate Expense Anomaly, Filtering & Audit Export Software</div>
    </div>
    <div class="controls">
      <input type="file" id="csvFile" accept=".csv" />
      <button onclick="uploadCSV()">Scan Custom CSV</button>
      <button class="btn-export" onclick="exportCSV()">Export Red Flags (.CSV)</button>
      <button class="btn-print" onclick="window.print()">Print / Save PDF</button>
    </div>
  </div>

  <div class="grid" id="kpis"></div>

  <div class="panel">
    <div style="font-weight:700; margin-bottom:12px; color:#38bdf8;">DEPARTMENTAL FRAUD EXPOSURE (INR)</div>
    <div id="chart"></div>
  </div>

  <div class="panel">
    <div class="toolbar">
      <div style="font-weight:700; color:#38bdf8;">TRANSACTION AUDIT LOG & RED FLAGS</div>
      <div class="controls">
        <input type="text" id="searchBox" placeholder="Search Employee / ID / Dept..." onkeyup="applyFilters()" />
        <select id="severityFilter" onchange="applyFilters()">
          <option value="ALL">All Severities</option>
          <option value="FLAGGED">All Red Flags Only</option>
          <option value="CRITICAL">CRITICAL Only</option>
          <option value="HIGH">HIGH Only</option>
          <option value="MEDIUM">MEDIUM Only</option>
          <option value="CLEAN">CLEAN Only</option>
        </select>
      </div>
    </div>
    <table>
      <thead><tr><th>ID</th><th>Timestamp</th><th>Employee</th><th>Department</th><th>Amount</th><th>Status</th><th>Audit Finding</th></tr></thead>
      <tbody id="tbody"></tbody>
    </table>
  </div>

<script>
let currentData = __DATA__;

function render(d) {
  currentData = d;
  document.getElementById('kpis').innerHTML = `
    <div class="card"><div class="card-label">Total Transactions</div><div class="card-val">${d.total_txns}</div></div>
    <div class="card"><div class="card-label">Red Flags Detected</div><div class="card-val danger">${d.flagged_count}</div></div>
    <div class="card"><div class="card-label">Leakage Exposure</div><div class="card-val warn">Rs.${d.flagged_amount.toLocaleString()}</div></div>
    <div class="card"><div class="card-label">Audit Risk Score</div><div class="card-val danger">${d.risk_score} / 100</div></div>
  `;

  let maxVal = Math.max(...Object.values(d.dept_exposure), 1);
  let chartHTML = '';
  for (let [dept, val] of Object.entries(d.dept_exposure)) {
    let pct = (val / maxVal) * 100;
    chartHTML += `<div class="bar-row"><div class="bar-label">${dept}</div><div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div><div style="width:110px; text-align:right; font-weight:700;">Rs.${val.toLocaleString()}</div></div>`;
  }
  document.getElementById('chart').innerHTML = chartHTML || '<div style="color:#94a3b8;">No anomalies detected.</div>';
  applyFilters();
}

function applyFilters() {
  let q = document.getElementById('searchBox').value.toLowerCase();
  let sev = document.getElementById('severityFilter').value;
  let filtered = currentData.rows.filter(r => {
    let matchText = r.id.toLowerCase().includes(q) || r.emp.toLowerCase().includes(q) || r.dept.toLowerCase().includes(q) || r.reasons.toLowerCase().includes(q);
    let matchSev = (sev === 'ALL') || (sev === 'FLAGGED' && r.severity !== 'CLEAN') || (r.severity === sev);
    return matchText && matchSev;
  });

  document.getElementById('tbody').innerHTML = filtered.map(r => `
    <tr>
      <td><b>${r.id}</b></td><td>${r.ts}</td><td>${r.emp}</td><td>${r.dept}</td>
      <td><b>Rs.${r.amt.toLocaleString()}</b></td>
      <td><span class="tag-${r.severity}">${r.severity}</span></td>
      <td>${r.reasons}</td>
    </tr>
  `).join('');
}

function exportCSV() {
  let flaggedRows = currentData.rows.filter(r => r.severity !== 'CLEAN');
  if (!flaggedRows.length) { alert("Koi red flag nahi mila export karne ke liye!"); return; }
let header = "ID,Timestamp,Employee,Department,Amount,Severity,Audit_Finding\n";
let body = flaggedRows.map(r => "${r.id}","${r.ts}","${r.emp}","${r.dept}",${r.amt},"${r.severity}","${r.reasons}").join("\n");
let blob = new Blob([header + body], { type: 'text/csv' });
let a = document.createElement('a');
a.href = URL.createObjectURL(blob);
a.download = "RONAK_QUANT_Forensic_Audit_Report.csv";
a.click();
}
function uploadCSV() {
let file = document.getElementById('csvFile').files[0];
if (!file) { alert("Pehle koi .csv file select kar bhai!"); return; }
let reader = new FileReader();
reader.onload = function(e) {
fetch('/analyze', { method: 'POST', body: e.target.result })
.then(res => res.json())
.then(data => render(data));
};
reader.readAsText(file);
}
render(currentData);



"""
class AuditHandler(BaseHTTPRequestHandler):
def do_GET(self):
data = json.dumps(analyze_csv(DEFAULT_CSV))
page = HTML_PAGE.replace("DATA", data).encode("utf-8")
self.send_response(200)
self.send_header("Content-Type", "text/html; charset=utf-8")
self.end_headers()
self.wfile.write(page)
def do_POST(self):
length = int(self.headers.get("Content-Length", 0))
body = self.rfile.read(length).decode("utf-8")
result = json.dumps(analyze_csv(body)).encode("utf-8")
self.send_response(200)
self.send_header("Content-Type", "application/json")
self.end_headers()
self.wfile.write(result)
def log_message(self, format, *args):
pass
if name == "main":
url = "http://127.0.0.1:8080"
print(f"\n[LIVE] RONAK QUANT v2.0 Running at {url}")
webbrowser.open(url)
HTTPServer(("127.0.0.1", 8080), AuditHandler).serve_forever()

