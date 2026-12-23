### Step 1: Onboard `DC01` to Azure Arc, AMA & Custom XPath DCR

1. In the Azure Portal, create a **Log Analytics workspace** (`law-hybrid-ad-lab`) and attach **Microsoft Sentinel** (activates the 31-day free trial).

![Proof - Log Analytics Workspace Deployment](Images/log-analytics-workspace.jpg)

![Proof - Microsoft Sentinel Workspace](Images/sentinel-workspace-created.jpg)
2. Go to **Azure Arc - Machines - + Add/Create - Add a single server**, generate the onboarding script, and run it in Administrator PowerShell on `DC01`.
3. In **Microsoft Sentinel - Data connectors**, enable **Windows Security Events via AMA** and **Microsoft Entra ID** (`SigninLogs`, `AuditLogs`).
4. Create a **Data Collection Rule (DCR)** for `DC01` using the custom XPath filter in [`dcr-xpath-security.xml`](dcr-xpath-security.xml) (`EventID=4624, 4625, 4662, 4672, 4768, 4769`).

![Proof - Azure Arc CLI Connected](Images/azure-arc-cli-connected.jpg)

![Proof - Azure Arc Connected and DCR](Images/azure-arc-ama-dcr.jpg)

![Proof - AMA Data Collection Rule Created](Images/ama-dcr-created.jpg)

---

### Step 2: Create Scheduled KQL Analytics Rules (Defender Portal)

Open the **Microsoft Defender portal** (`https://security.microsoft.com`) -> **Investigation & response - Detection - Analytics - + Create - Scheduled query rule**.

Create all 4 rules from [`kql-rules.kql`](kql-rules.kql), mapping `Account` and `IP` entities and assigning the MITRE ATT&CK technique IDs (`T1558.003`, `T1558.004`, `T1003.006`, `T1098.001`).

![Proof - Sentinel KQL Analytics Rules](Images/sentinel-kql-rules.jpg)

---

### Step 3: Build Logic App SOAR Playbook (`revokeSignInSessions`)

1. Create a **Logic App (Consumption)** named **`SOAR-Revoke-Compromised-Sessions`**.
2. Go to **Identity - System assigned**, turn **Status** to **On**, and copy the **Object (principal) ID**.

![Proof - Logic App Managed Identity RBAC](Images/soar-managed-identity-rbac.jpg)
3. Run the following in PowerShell to assign `User.RevokeSessions.All` to the Logic App's System-Assigned Managed Identity:

```powershell
$LogicAppManagedIdentityObjectId = "<LogicApp-ManagedIdentity-ObjectID>"

Connect-MgGraph -Scopes "AppRoleAssignment.ReadWrite.All", "Application.Read.All"

$graphSp = Get-MgServicePrincipal -Filter "appId eq '00000003-0000-0000-c000-000000000000'"
$role = $graphSp.AppRoles | Where-Object { $_.Value -eq "User.RevokeSessions.All" }

New-MgServicePrincipalAppRoleAssignment `
    -ServicePrincipalId $LogicAppManagedIdentityObjectId `
    -PrincipalId $LogicAppManagedIdentityObjectId `
    -ResourceId $graphSp.Id `
    -AppRoleId $role.Id

Write-Host "[+] Assigned User.RevokeSessions.All to Logic App Managed Identity." -ForegroundColor Green
```
4. In **Logic App Designer**, wire:
   - **Trigger:** `Microsoft Sentinel incident`
   - **Action 1:** `Entities - Get Accounts`
   - **Action 2 (`For each`):** `HTTP` POST to `https://graph.microsoft.com/v1.0/users/@{items('For_each')?['Name']}/revokeSignInSessions` using System-assigned Managed Identity (`https://graph.microsoft.com`)
   - **Action 3:** `Add comment to incident (V3)`
5. In **Microsoft Sentinel - Automation**, create an **Automation Rule** to trigger `SOAR-Revoke-Compromised-Sessions` on incident creation.

![Proof - Logic App SOAR Workflow](Images/logic-app-soar-designer.jpg)

![Proof - Sentinel Automation Rule](Images/automation-rule-enabled.jpg)

---

### Verification

Trigger an attack (e.g., `impacket-secretsdump` or `impacket-GetUserSPNs`), confirm the incident fires in Sentinel/Defender, and verify the Logic App run history shows `204 No Content` with a confirmation comment added to the incident.

![Proof - Sentinel Incidents Fired](Images/sentinel-incidents-fired.jpg)

![Proof - Sentinel Incident and SOAR Execution](Images/sentinel-soar-execution-proof.jpg)
