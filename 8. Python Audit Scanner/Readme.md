# Phase 3 (Part 1): Automated Hybrid Identity Audit Scanner (LDAP + Microsoft Graph API)

This scanner audits both on-premises Active Directory (`corp.local`) and cloud Microsoft Entra ID concurrently:

- **On-Premises AD (`ldap3`):**
  1. **Kerberoastable SPNs:** Users with a `servicePrincipalName` (excluding `krbtgt`) lacking strict AES128/AES256 enforcement (`msDS-SupportedEncryptionTypes` != `24`).
  2. **AS-REP Roastable Accounts:** Users with Kerberos Pre-Authentication disabled (`userAccountControl` bit `4194304`).
- **Microsoft Entra ID (`msal` + Microsoft Graph API):**
  3. **Non-MFA Registered Users:** Queries `/reports/authenticationMethods/userRegistrationDetails` for `isMfaRegistered == false`.
  4. **Stale App Secrets (>180 Days):** Queries `/applications` and flags `passwordCredentials` older than 180 days (or expiring/missing rotation hygiene).

---

## Step 1: Register an Audit App in Microsoft Entra ID

1. Go to **Entra ID > App registrations > + New registration**, name it `Hybrid-Identity-Audit-Scanner`, and click **Register**.
2. Copy the **Application (client) ID** and **Directory (tenant) ID**.
3. Go to **Certificates & secrets > + New client secret**, create a secret, and copy its **Value**.
4. Go to **API permissions > + Add a permission > Microsoft Graph > Application permissions** and add:
   - `AuditLog.Read.All`
   - `Application.Read.All`
   - `UserAuthenticationMethod.Read.All`
   - `Directory.Read.All`
5. Click **Grant admin consent for \<your tenant\>**.

---

## Step 2: Run the Scanner on `KALI01`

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

## Verification
- Run **BEFORE** Phase 2 remediation to confirm `svc_sql`, `svc_legacy`, and any non-MFA/stale-secret accounts are flagged.
- Run **AFTER** Phase 2 remediation to verify `kerberoastable_users` and `asrep_roastable_users` return empty `[]`.
- Add your terminal output screenshot here.
