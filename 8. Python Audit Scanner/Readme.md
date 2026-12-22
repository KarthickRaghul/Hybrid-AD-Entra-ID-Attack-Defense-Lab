### Step 1: Register Audit App in Microsoft Entra ID

Go to **Entra ID - App registrations - + New registration**, name it **`Hybrid-Identity-Audit-Scanner`**, and click **Register**.

1. Copy the **Application (client) ID** and **Directory (tenant) ID**.
2. Go to **Certificates & secrets - + New client secret**, create a secret, and copy its **Value**.
3. Go to **API permissions - + Add a permission - Microsoft Graph - Application permissions** and add:
   - `AuditLog.Read.All`
   - `Application.Read.All`
   - `UserAuthenticationMethod.Read.All`
   - `Directory.Read.All`
4. Click **Grant admin consent**.

![Proof - App Registration and API Permissions](Images/scanner-app-registration.png)

---

### Step 2: Run `audit_scanner.py` on `KALI01`

```bash
cd "8. Python Audit Scanner"
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export AD_SERVER="192.168.56.10"
export AD_USER="corp\\svc_sql"
export AD_PASSWORD="<YourPassword>"
export AD_BASE_DN="DC=corp,DC=local"

export ENTRA_TENANT_ID="<your-tenant-id>"
export ENTRA_CLIENT_ID="<your-client-id>"
export ENTRA_CLIENT_SECRET="<your-client-secret>"

python3 audit_scanner.py --output audit_report.json
```

---

### Verification

Run once **before** remediation (to flag `svc_sql`, `svc_legacy`, non-MFA users, and stale secrets) and once **after** remediation (to confirm on-prem findings are empty `[]`).

![Proof - Python Audit Scanner Output](Images/scanner-output-proof.jpg)
