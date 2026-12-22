# Phase 3 (Part 2): Azure Arc + AMA, Sentinel KQL Analytics & Logic App SOAR

---

## Step 1: Onboard `DC01` to Azure Arc + AMA + Custom XPath DCR

1. **Create Log Analytics Workspace & Enable Microsoft Sentinel:**
   - In Azure Portal, create a **Log Analytics workspace** (e.g., `law-hybrid-ad-lab`).
   - Search **Microsoft Sentinel > Create**, attach it to `law-hybrid-ad-lab` (activates the 31-day free trial).
2. **Onboard `DC01` via Azure Arc:**
   - Search **Azure Arc > Machines > + Add/Create > Add a single server**.
   - Generate the PowerShell onboarding script and run it in an elevated PowerShell on `DC01`.
3. **Deploy Azure Monitor Agent (AMA) & Custom XPath DCR:**
   - In **Microsoft Sentinel > Data connectors**, install **Windows Security Events via AMA** and **Microsoft Entra ID** (`SigninLogs`, `AuditLogs`).
   - Create a **Data Collection Rule (DCR)** targeting `DC01` using the custom XPath filter in [`dcr-xpath-security.xml`](dcr-xpath-security.xml) so only high-signal Event IDs (`4624`, `4625`, `4662`, `4672`, `4768`, `4769`) are ingested.

---

## Step 2: Deploy Scheduled KQL Analytics Rules (Microsoft Defender Portal)

Open the **Microsoft Defender portal** (`https://security.microsoft.com`) -> **Investigation & response > Detection > Analytics > + Create > Scheduled query rule**.

Create all 4 rules from [`kql-rules.kql`](kql-rules.kql):
1. **Kerberoasting Activity (`T1558.003`)** — Event ID `4769` with `TicketEncryptionType == "0x17"`
2. **AS-REP Roasting Request (`T1558.004`)** — Event ID `4768` with `PreAuthType == 0`
3. **Potential DCSync Operation (`T1003.006`)** — Event ID `4662` with replication GUIDs (excluding `*$%` and `MSOL_*`)
4. **Service Principal Credential Modification (`T1098.001`)** — Entra `AuditLogs` secret/certificate additions

Map `Account` and `IP` entities and assign the corresponding MITRE ATT&CK tactic/technique on each rule.

---

## Step 3: Build Logic App SOAR Playbook (Automated Session Revocation)

1. In Azure Portal, create a **Logic App (Consumption)** named `SOAR-Revoke-Compromised-Sessions`.
2. Under **Identity > System assigned**, set **Status** to **On** and copy the **Object (principal) ID**.
3. Run [`Grant-LogicAppGraphPerm.ps1`](Grant-LogicAppGraphPerm.ps1) in PowerShell to grant `User.RevokeSessions.All` to the Logic App's Managed Identity.
4. In **Logic App Designer**, build the workflow:
   - **Trigger:** `Microsoft Sentinel incident` (when a response to an Azure Sentinel incident is triggered).
   - **Action 1:** `Entities - Get Accounts` (pass `Incident Entities`).
   - **Action 2 (`For each` account):** `HTTP` POST to:
     `https://graph.microsoft.com/v1.0/users/@{items('For_each')?['Name']}/revokeSignInSessions`
     *(Authentication: Managed Identity -> System-assigned managed identity, Audience: `https://graph.microsoft.com`)*.
   - **Action 3:** `Add comment to incident (V3)` confirming session revocation.
5. In **Microsoft Sentinel > Automation**, create an **Automation Rule** that triggers `SOAR-Revoke-Compromised-Sessions` whenever a High/Medium incident is created.

---

## Verification
- Re-run one Phase 2 attack (e.g., `secretsdump.py` or `GetUserSPNs.py`), wait for the KQL rule interval, and verify:
  1. Incident appears in Defender Portal / Sentinel.
  2. Logic App run history shows `204 No Content` from `revokeSignInSessions`.
  3. Automated comment is posted to the incident.
- Add your screenshots here.
