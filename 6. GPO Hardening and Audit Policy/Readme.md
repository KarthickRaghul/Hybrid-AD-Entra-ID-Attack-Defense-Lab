### Step 1: Create Remaining Conditional Access Policies

You already created **`CA01-Require-MFA-All-Users`**. Go to **Entra ID - Protection - Conditional Access - Policies - + New policy** and create the remaining two baseline policies.

#### Policy 2: `CA02-Block-Legacy-Authentication`

- **Users:** All users (Exclude your Break-Glass Global Admin account)
- **Target resources:** All cloud apps
- **Conditions - Client apps:** Check **Exchange ActiveSync clients** and **Other clients** *(leave Browser and Mobile apps/desktop clients unchecked)*
- **Grant:** **Block access**
- **Enable policy:** **On**

![CA02 Block Legacy Auth](Images/ca02-block-legacy-auth.jpg)

---

#### Policy 3: `CA03-Risk-Based-Access-P2`

- **Users:** All users (Exclude Break-Glass Global Admin)
- **Target resources:** All cloud apps
- **Conditions - Sign-in risk:** Check **Medium** and **High**
- **Grant:** **Grant access** and check **Require multifactor authentication**
- **Session:** Sign-in frequency - **Every time**
- **Enable policy:** **On**

![CA03 Risk Based Access](Images/ca03-risk-based-access.jpg)

![All Conditional Access Policies On](Images/ca-policies-all-on.jpg)

---

### Step 2: Enable Advanced Audit Policy & Domain-Root SACL (Before Phase 2 Attacks)

On `DC01`, open **Server Manager - Tools - Group Policy Management (`gpmc.msc`)** and edit **`Default Domain Controllers Policy`**.

Go to **Computer Configuration - Policies - Windows Settings - Security Settings - Advanced Audit Policy Configuration - Audit Policies**:

1. **Account Logon:**
   - `Audit Kerberos Authentication Service` -> **Success, Failure**
   - `Audit Kerberos Service Ticket Operations` -> **Success, Failure**

![Advanced Audit Policy - Kerberos](Images/audit-kerberos.jpg)

2. **DS Access:**
   - `Audit Directory Service Access` -> **Success, Failure**

![Advanced Audit Policy - DS Access](Images/audit-ds-access.jpg)

Run `gpupdate /force` in Administrator PowerShell on `DC01`, then apply the Domain-Root SACL so `Event ID 4662` is logged for DCSync:

```powershell
Import-Module ActiveDirectory

$domainDN = (Get-ADDomain).DistinguishedName
$adPath = "AD:$domainDN"
$acl = Get-Acl -Path $adPath

$everyoneSid = New-Object System.Security.Principal.SecurityIdentifier("S-1-1-0")
$replicationGuids = @(
    [GUID]"1131f6aa-9c07-11d1-f79f-00c04fc2dcd2", # Replicating Directory Changes
    [GUID]"1131f6ad-9c07-11d1-f79f-00c04fc2dcd2"  # Replicating Directory Changes All
)

foreach ($guid in $replicationGuids) {
    $auditRule = New-Object System.DirectoryServices.ActiveDirectoryAuditRule(
        $everyoneSid,
        [System.DirectoryServices.ActiveDirectoryRights]::ExtendedRight,
        [System.Security.AccessControl.AuditFlags]::Success,
        $guid,
        [System.DirectoryServices.ActiveDirectorySecurityInheritance]::None
    )
    $acl.AddAuditRule($auditRule)
}

Set-Acl -Path $adPath -AclObject $acl
Write-Host "[+] Domain-Root SACL applied for DCSync detection (Event ID 4662)." -ForegroundColor Green
```

![Domain-Root SACL Applied](Images/audit-policy-sacl.jpg)

---

### Step 3: Stage Baseline Hardening GPOs (Link After Phase 2 Attacks)

Create these three GPOs in **`gpmc.msc`** (keep them unlinked until after you capture the "BEFORE" BloodHound graph and run the Phase 2 attacks):

1. **`GPO-Tier0-2-Isolation`** (Link to `OU=Tier1` and `OU=Tier2` after attacks):
   - **Computer Configuration - Policies - Windows Settings - Security Settings - Local Policies - User Rights Assignment**
   - **Deny log on locally:** `CORP\Tier0_Admins`, `CORP\Domain Admins`
   - **Deny log on through Remote Desktop Services:** `CORP\Tier0_Admins`, `CORP\Domain Admins`
   - **Deny access to this computer from the network:** `CORP\Tier0_Admins`, `CORP\Domain Admins`

![GPO Tier 0-2 Isolation](Images/gpo-tier-isolation.jpg)

2. **`GPO-SMB-Signing`** (Link to `corp.local` after attacks):
   - **Computer Configuration - Policies - Windows Settings - Security Settings - Local Policies - Security Options**
   - `Microsoft network server: Digitally sign communications (always)` -> **Enabled**
   - `Microsoft network client: Digitally sign communications (always)` -> **Enabled**

![GPO SMB Signing](Images/gpo-smb-signing.jpg)

3. **`GPO-LDAP-Signing-ChannelBinding`** (Link to `OU=Domain Controllers` after attacks):
   - `Domain controller: LDAP server signing requirements` -> **Require signing**
   - `Domain controller: LDAP server channel binding token requirements` -> **Always**

![GPO LDAP Signing and Channel Binding](Images/gpo-ldap-signing.jpg)
