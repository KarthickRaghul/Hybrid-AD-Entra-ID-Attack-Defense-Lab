### Global Admin MFA & Passkey Enrollment

Configured multi-factor authentication on the tenant Global Administrator account (`admin`) via `aka.ms/mysecurityinfo`, enrolling both **Microsoft Authenticator (Push MFA)** and a synced **Passkey** to eliminate single-factor password reliance before enforcing Conditional Access policies.

![Global Admin MFA and Passkey](Images/global-admin-mfa-passkey.png)

## Usage Location & P2 License Assignment

Set the usage location to **India** and assigned a **Microsoft Entra ID P2** license directly to the on-premises synced `Tier1` user (`it_backup`) in the Microsoft 365 admin center, enabling Conditional Access enforcement and Privileged Identity Management (PIM) eligibility.

![Usage Location and P2 License Assignment](Images/usage-location-p2-license.png)


## License Replication Verification

Confirmed direct propagation of the **Microsoft Entra ID P2** license (`State: Active`, `4/4` enabled services) on `it_backup` inside the Microsoft Entra admin center prior to configuring Conditional Access and Just-in-Time (JIT) role elevation.

![P2 License Replication Verification](Images/p2-license-replication-verified.png)

## Create and Enable the MFA Conditional Access Policy

Go to **Entra ID - Conditional Access - Policies - + New policy**, and name it **`CA01-Require-MFA-All-Users`**

Use the below settings 

![CA01 Users Include and Exclude](Images/ca01-users-include-exclude.png)


![CA01 Enabled On](Images/ca01-enabled-on.jpg)

## Assign an Eligible PIM Role to it_backup and Test JIT Elevation

Go to **ID Governance - Privileged Identity Management - Microsoft Entra roles - Roles - + Add assignments**, choose **Security Administrator**, select **`it_backup`**, set **Assignment type** to **Eligible** (never Active), and click **Assign**. Open an Incognito window, sign into **IT** account to complete its MFA prompt, and activate **Security Administrator** under **PIM - My roles**.

![PIM Eligible Security Administrator](Images/pim-eligible-security-admin.png)

## Domain-Join Win 11 to corp.local and Move to Tier2 OU

![WS01 Domain Join](Images/ws01-domain-join.png)

