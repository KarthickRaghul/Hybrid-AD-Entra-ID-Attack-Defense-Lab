# Phase 1 (Part 2): Zero Trust Completion, GPO Hardening & Audit Policy

> [!IMPORTANT]
> **Order of Execution:**
> - **Apply BEFORE Phase 2 Attacks:** Remaining Conditional Access policies + **Advanced Audit Policy GPO** + **Domain-Root SACL** (required so `DC01` logs Event IDs `4769`, `4768`, and `4662` during your attacks).
> - **Apply AFTER Phase 2 Attacks (for Before/After comparison):** Tier 0–2 Isolation GPO, SMB Signing GPO, and LDAP Signing & Channel Binding GPO.

---

## Step 1: Finish Remaining Conditional Access Policies (Entra Admin Center)

You already created **`CA01-Require-MFA-All-Users`**. Add the two remaining baseline policies under **Entra ID > Protection > Conditional Access > Policies > + New policy**:

### Policy 2: `CA02-Block-Legacy-Authentication`
- **Users:** All users (Exclude your Break-Glass Global Admin account)
- **Target resources:** All cloud apps
- **Conditions > Client apps:** Check **Exchange ActiveSync clients** and **Other clients**
- **Grant:** **Block access**
- **Enable policy:** **On**

### Policy 3: `CA03-Risk-Based-Access-P2`
- **Users:** All users (Exclude Break-Glass Global Admin)
- **Target resources:** All cloud apps
- **Conditions > Sign-in risk:** Check **Medium** and **High**
- **Grant:** **Grant access** -> Require **Multifactor authentication**
- **Session:** Sign-in frequency -> **Every time**
- **Enable policy:** **On**

---

## Step 2: Enable Advanced Audit Policy & Domain-Root SACL (Do This BEFORE Phase 2)

Open **Group Policy Management (`gpmc.msc`)** on `DC01` and edit **`Default Domain Controllers Policy`** (`Computer Configuration > Policies > Windows Settings > Security Settings > Advanced Audit Policy Configuration > Audit Policies`):

1. **Account Logon:**
   - `Audit Kerberos Authentication Service` -> **Success, Failure**
   - `Audit Kerberos Service Ticket Operations` -> **Success, Failure**
2. **DS Access:**
   - `Audit Directory Service Access` -> **Success, Failure**

Run `gpupdate /force` in an elevated PowerShell on `DC01`, then apply the **Domain-Root SACL** so DCSync (`Event ID 4662`) is logged (see [`scripts/Enable-DCSync-SACL.ps1`](scripts/Enable-DCSync-SACL.ps1)):

```powershell
# Run in elevated PowerShell on DC01
.\scripts\Enable-DCSync-SACL.ps1
```

---

## Step 3: Build Baseline Hardening GPOs (Link AFTER Phase 2 Attacks)

Create these three GPOs in **`gpmc.msc`** (leave them unlinked or disabled until you finish capturing your "BEFORE" BloodHound graph and Phase 2 attacks):

1. **`GPO-Tier0-2-Isolation`** (Link to `OU=Tier1` and `OU=Tier2`):
   - `Computer Configuration > Policies > Windows Settings > Security Settings > Local Policies > User Rights Assignment`:
     - **Deny log on locally:** `CORP\Tier0_Admins`, `CORP\Domain Admins`
     - **Deny log on through Remote Desktop Services:** `CORP\Tier0_Admins`, `CORP\Domain Admins`
     - **Deny access to this computer from the network:** `CORP\Tier0_Admins`, `CORP\Domain Admins`
2. **`GPO-SMB-Signing`** (Link to `corp.local` / `Default Domain Policy`):
   - `Computer Configuration > Policies > Windows Settings > Security Settings > Local Policies > Security Options`:
     - `Microsoft network server: Digitally sign communications (always)` -> **Enabled**
     - `Microsoft network client: Digitally sign communications (always)` -> **Enabled**
3. **`GPO-LDAP-Signing-ChannelBinding`** (Link to `OU=Domain Controllers`):
   - `Domain controller: LDAP server signing requirements` -> **Require signing**
   - `Domain controller: LDAP server channel binding token requirements` -> **Always**

---

## Verification
- Run `gpresult /r` on `DC01` and `WS01` after linking to verify GPO application.
- Add your screenshots here once verified:
  - `CA02 / CA03 policies`
  - `gpmc.msc GPO links`
