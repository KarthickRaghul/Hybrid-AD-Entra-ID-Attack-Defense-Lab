### Global Admin MFA & Passkey Enrollment

Configured multi-factor authentication on the tenant Global Administrator account (`admin`) via `aka.ms/mysecurityinfo`, enrolling both **Microsoft Authenticator (Push MFA)** and a synced **Passkey** to eliminate single-factor password reliance before enforcing Conditional Access policies.

![Pasted image 20261202160542](Images/Pasted%20image%2020261202160542.png)

## Usage Location & P2 License Assignment

Set the usage location to **India** and assigned a **Microsoft Entra ID P2** license directly to the on-premises synced `Tier1` user (`it_backup`) in the Microsoft 365 admin center, enabling Conditional Access enforcement and Privileged Identity Management (PIM) eligibility.

![Pasted image 20261202162405](Images/Pasted%20image%2020261202162405.png)


## License Replication Verification

Confirmed direct propagation of the **Microsoft Entra ID P2** license (`State: Active`, `4/4` enabled services) on `it_backup` inside the Microsoft Entra admin center prior to configuring Conditional Access and Just-in-Time (JIT) role elevation.

![Pasted image 20261202163152](Images/Pasted%20image%2020261202163152.png)

## Create and Enable the MFA Conditional Access Policy

Go to **Entra ID - Conditional Access - Policies - + New policy**, and name it **`CA01-Require-MFA-All-Users`**

Use the below settings 

![Pasted image 20261208161515](Images/Pasted%20image%2020261208161515.png)


![Pasted image 20261208161356](Images/Pasted%20image%2020261208161356.png)

## Assign an Eligible PIM Role to it_backup and Test JIT Elevation

Go to **ID Governance - Privileged Identity Management - Microsoft Entra roles - Roles - + Add assignments**, choose **Security Administrator**, select **`it_backup`**, set **Assignment type** to **Eligible** (never Active), and click **Assign**. Open an Incognito window, sign into **IT** account to complete its MFA prompt, and activate **Security Administrator** under **PIM - My roles**.

![Pasted image 20261208162339](Images/Pasted%20image%2020261208162339.png)

## Domain-Join Win 11 to corp.local and Move to Tier2 OU

![Pasted image 20261208164028](Images/Pasted%20image%2020261208164028.png)

