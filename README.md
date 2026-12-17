# 🛡️ RONAK QUANT // Forensic Fraud Detection Engine (v2.0)

A real-time, zero-dependency Python web application designed to audit corporate expense ledgers, detect financial anomalies, quantify leakage exposure, and export compliance-ready audit reports.

---

## 🚀 Key Forensic Capabilities
* **Duplicate Invoice Detection:** Flags identical vendor/employee claims submitted with matching timestamps, departments, and amounts.
* **Off-Hour Approval Monitoring:** Identifies high-risk transactions approved outside standard business windows (`10:00 PM – 06:00 AM`).
* **Threshold Splitting Detection:** Catches structured expense claims (`₹45,000 – ₹49,999`) deliberately split just below the `₹50,000` executive approval limit.
* **High-Value Spike Alerts:** Flags single-transaction anomalies exceeding `₹60,000`.
* **Interactive Audit Dashboard:**
  * Live **KPI Summary Cards** (Total Transactions, Red Flags, Leakage Exposure, Audit Risk Score).
  * **Departmental Fraud Exposure** visual bar chart.
  * **Real-Time Search & Severity Filter** (`CRITICAL`, `HIGH`, `MEDIUM`, `CLEAN`).
  * **1-Click Export** to `.CSV` audit report and printable **PDF Compliance Report**.

---

## 🛠️ Tech Stack
* **Backend & Server:** Python 3 (`http.server`, `csv`, `json`, `datetime`) — *Zero third-party dependencies*
* **Frontend Dashboard:** HTML5, CSS3 (Dark Enterprise UI), Vanilla JavaScript

---

## ▶️ How to Run Locally
1. Clone the repository or download `fraud_software.py`:
   ```bash
   git clone https://github.com
   cd forensic-fraud-detection-engine
   ```
2. Launch the engine:
   ```bash
   python fraud_software.py
   ```
3. The interactive dashboard automatically opens in your default browser at `http://127.0.0.1:8080`.
4. ## 📊 Live Interactive Dashboard

### Executive KPI & Departmental Fraud Exposure
![Dashboard Overview](dashboard_overview.png)

### Real-Time Transaction Audit Log & Red Flags
![Transaction Audit Log](audit_log_table.png)


---

## 👤 Author
**Ronak Singh** — *ACCA Candidate | Financial & Forensic Data Analyst*  
[LinkedIn](https://linkedin.com) | [GitHub](https://github.com)
