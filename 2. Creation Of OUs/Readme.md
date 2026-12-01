### Through GUI

### Part 1: Promoting `DC01` to a Domain Controller (via Server Manager UI)

**1.Open the Promotion Wizard:** Server Manager Top Bar.

In **Server Manager**, look at the top-right bar next to **Manage** and click the **yellow triangle warning flag** (seen in your earlier screenshot), then click **Promote this server to a domain controller**. _Verification:_ The **Active Directory Domain Services Configuration Wizard** opens.

---

**2.Create the corp.local Forest:** Deployment Configuration.

Select **Add a new forest**, type **`corp.local`** in the **Root domain name** box, and click **Next**.

_Verification:_ The wizard moves to the **Domain Controller Options** screen.

---

**3.Set DSRM Password:** Domain Controller Options.

Leave **Domain Name System (DNS) server** and **Global Catalog (GC)** checked, type a recovery password (like `Admin@12345`) in both password boxes, and click **Next**.

_Verification:_ You reach the **DNS Options** page (click **Next** through DNS Options, NetBIOS Name `CORP`, and Paths until **Prerequisites Check**).

---

**4.Install and Restart:** Prerequisites Check.

Once the green checkmark says _"All prerequisite checks passed successfully"_, click **Install**.

_Verification:_ Windows configures Active Directory and automatically restarts `DC01`. When it turns back on, log in as **`CORP\Administrator`**.

---
### Part 2: Creation of OUs, Users & Vulnerabilities (via Active Directory UI)

After `DC01` restarts and you log back in, open **Server Manager > Tools > Active Directory Users and Computers**:

1. **Turn on Advanced Features (Needed for SPNs & Permissions)**
    
    - In the top menu of **Active Directory Users and Computers**, click **View > Advanced Features**.
        
    - _Verification:_ Extra folders like `System` and `Program Data` appear under `corp.local`.
        
2. **Create the 5 Organizational Units (Folders)**
    
    - Right-click **`corp.local`** on the left, click **New > Organizational Unit**, type **`Tier0`**, uncheck _Protect container from accidental deletion_, and click **OK**.
        ```powershell
Import-Module ActiveDirectory

# 1. Create Tiered Organizational Units (Folders)
$OUs = @("Tier0", "Tier1", "Tier2", "ServiceAccounts", "Groups")
foreach ($OU in $OUs) {
    New-ADOrganizationalUnit -Name $OU -Path "DC=corp,DC=local" -ProtectedFromAccidentalDeletion $false
}

# 2. Create Functional Security Groups
New-ADGroup -Name "Tier0_Admins" -GroupScope Global -GroupCategory Security -Path "OU=Tier0,DC=corp,DC=local"
New-ADGroup -Name "Tier1_Admins" -GroupScope Global -GroupCategory Security -Path "OU=Tier1,DC=corp,DC=local"
New-ADGroup -Name "Tier2_Admins" -GroupScope Global -GroupCategory Security -Path "OU=Tier2,DC=corp,DC=local"

# 3. Create Vulnerable Account 1: Kerberoastable Account (svc_sql)
$passSQL = ConvertTo-SecureString "Password123!" -AsPlainText -Force
New-ADUser -Name "svc_sql" -SamAccountName "svc_sql" -UserPrincipalName "svc_sql@corp.local" `
    -Path "OU=ServiceAccounts,DC=corp,DC=local" -AccountPassword $passSQL -Enabled $true -PasswordNeverExpires $true
Set-ADUser -Identity "svc_sql" -ServicePrincipalNames @{Add="MSSQLSvc/dc01.corp.local:1433"}

# 4. Create Vulnerable Account 2: AS-REP Roastable Account (svc_legacy)
$passLegacy = ConvertTo-SecureString "LegacyPass2024!" -AsPlainText -Force
New-ADUser -Name "svc_legacy" -SamAccountName "svc_legacy" -UserPrincipalName "svc_legacy@corp.local" `
    -Path "OU=ServiceAccounts,DC=corp,DC=local" -AccountPassword $passLegacy -Enabled $true -PasswordNeverExpires $true
Set-ADAccountControl -Identity "svc_legacy" -DoesNotRequirePreAuth $true

# 5. Create Vulnerable Account 3: DCSync Vulnerable Account (it_backup)
$passBackup = ConvertTo-SecureString "BackupAdmin2024!" -AsPlainText -Force
New-ADUser -Name "it_backup" -SamAccountName "it_backup" -UserPrincipalName "it_backup@corp.local" `
    -Path "OU=Tier1,DC=corp,DC=local" -AccountPassword $passBackup -Enabled $true -PasswordNeverExpires $true

# Give it_backup DCSync replication permissions on the domain
$domainDN = (Get-ADDomain).DistinguishedName
$sid = (Get-ADUser -Identity "it_backup").SID
$acl = Get-Acl "AD:$domainDN"

$guid1 = [GUID]"1131f6aa-9c07-11d1-f79f-00c04fc2dcd2"
$guid2 = [GUID]"1131f6ad-9c07-11d1-f79f-00c04fc2dcd2"
$ace1 = New-Object System.DirectoryServices.ActiveDirectoryAccessRule($sid, "ExtendedRight", "Allow", $guid1)
$ace2 = New-Object System.DirectoryServices.ActiveDirectoryAccessRule($sid, "ExtendedRight", "Allow", $guid2)

$acl.AddAccessRule($ace1)
$acl.AddAccessRule($ace2)
Set-Acl "AD:$domainDN" -AclObject $acl

Write-Host "[+] Tiered OUs, Security Groups, and Vulnerable Accounts Successfully Provisioned." -ForegroundColor Green
    - Repeat this to create **`Tier1`**, **`Tier2`**, **`ServiceAccounts`**, and **`Groups`**.
        
    - _Verification:_ All 5 new folders appear under `corp.local` in the left sidebar.
        
3. **Create the 3 Security Groups**
    
    - Right-click the **`Tier0`** folder > **New > Group**, name it **`Tier0_Admins`** (Global / Security), and click **OK**.
        
    - Repeat to create **`Tier1_Admins`** inside `Tier1`, and **`Tier2_Admins`** inside `Tier2`.
        
    - _Verification:_ Each Tier folder contains its matching admin security group.
        
4. **Create the 3 Vulnerable Users**
    
    - **User 1 (`svc_sql` — Kerberoasting):** Right-click **`ServiceAccounts`** > **New > User**, enter `svc_sql` for First name and User logon name, set password to `Password123!` (check _Password never expires_), and click **Finish**. Then double-click **`svc_sql`**, open the **Attribute Editor** tab, find **`servicePrincipalName`**, click **Edit**, add `MSSQLSvc/dc01.corp.local:1433`, and click **OK**.
        
    - **User 2 (`svc_legacy` — AS-REP Roasting):** Create `svc_legacy` inside **`ServiceAccounts`** with password `LegacyPass2024!`. Double-click **`svc_legacy`**, go to the **Account** tab, scroll down under _Account options_ and check **Do not require Kerberos preauthentication**, then click **OK**.
        
    - **User 3 (`it_backup` — DCSync):** Create `it_backup` inside **`Tier1`** with password `BackupAdmin2024!`. Right-click **`corp.local`** at the top > **Properties > Security tab > Add**, type `it_backup`, select it, and check **Allow** for both **Replicating Directory Changes** and **Replicating Directory Changes All**, then click **OK**.
        
    - _Verification:_ All 3 users appear in their folders with their respective SPN, pre-auth, and replication permissions configured.

---

### Through Command:

```powershell
Import-Module ActiveDirectory

# 1. Create Tiered Organizational Units (Folders)
$OUs = @("Tier0", "Tier1", "Tier2", "ServiceAccounts", "Groups")
foreach ($OU in $OUs) {
    New-ADOrganizationalUnit -Name $OU -Path "DC=corp,DC=local" -ProtectedFromAccidentalDeletion $false
}

# 2. Create Functional Security Groups
New-ADGroup -Name "Tier0_Admins" -GroupScope Global -GroupCategory Security -Path "OU=Tier0,DC=corp,DC=local"
New-ADGroup -Name "Tier1_Admins" -GroupScope Global -GroupCategory Security -Path "OU=Tier1,DC=corp,DC=local"
New-ADGroup -Name "Tier2_Admins" -GroupScope Global -GroupCategory Security -Path "OU=Tier2,DC=corp,DC=local"

# 3. Create Vulnerable Account 1: Kerberoastable Account (svc_sql)
$passSQL = ConvertTo-SecureString "Password123!" -AsPlainText -Force
New-ADUser -Name "svc_sql" -SamAccountName "svc_sql" -UserPrincipalName "svc_sql@corp.local" `
    -Path "OU=ServiceAccounts,DC=corp,DC=local" -AccountPassword $passSQL -Enabled $true -PasswordNeverExpires $true
Set-ADUser -Identity "svc_sql" -ServicePrincipalNames @{Add="MSSQLSvc/dc01.corp.local:1433"}

# 4. Create Vulnerable Account 2: AS-REP Roastable Account (svc_legacy)
$passLegacy = ConvertTo-SecureString "LegacyPass2024!" -AsPlainText -Force
New-ADUser -Name "svc_legacy" -SamAccountName "svc_legacy" -UserPrincipalName "svc_legacy@corp.local" `
    -Path "OU=ServiceAccounts,DC=corp,DC=local" -AccountPassword $passLegacy -Enabled $true -PasswordNeverExpires $true
Set-ADAccountControl -Identity "svc_legacy" -DoesNotRequirePreAuth $true

# 5. Create Vulnerable Account 3: DCSync Vulnerable Account (it_backup)
$passBackup = ConvertTo-SecureString "BackupAdmin2024!" -AsPlainText -Force
New-ADUser -Name "it_backup" -SamAccountName "it_backup" -UserPrincipalName "it_backup@corp.local" `
    -Path "OU=Tier1,DC=corp,DC=local" -AccountPassword $passBackup -Enabled $true -PasswordNeverExpires $true

# Give it_backup DCSync replication permissions on the domain
$domainDN = (Get-ADDomain).DistinguishedName
$sid = (Get-ADUser -Identity "it_backup").SID
$acl = Get-Acl "AD:$domainDN"

$guid1 = [GUID]"1131f6aa-9c07-11d1-f79f-00c04fc2dcd2"
$guid2 = [GUID]"1131f6ad-9c07-11d1-f79f-00c04fc2dcd2"
$ace1 = New-Object System.DirectoryServices.ActiveDirectoryAccessRule($sid, "ExtendedRight", "Allow", $guid1)
$ace2 = New-Object System.DirectoryServices.ActiveDirectoryAccessRule($sid, "ExtendedRight", "Allow", $guid2)

$acl.AddAccessRule($ace1)
$acl.AddAccessRule($ace2)
Set-Acl "AD:$domainDN" -AclObject $acl

Write-Host "[+] Tiered OUs, Security Groups, and Vulnerable Accounts Successfully Provisioned." -ForegroundColor Green
```

