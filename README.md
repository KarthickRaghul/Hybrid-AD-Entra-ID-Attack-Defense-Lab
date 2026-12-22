# Hybrid AD & Entra ID Attack-Defense Lab

End-to-end hybrid identity engineering, adversary emulation, and detection/SOAR lab built across on-premises Active Directory (`corp.local`) and Microsoft Entra ID.

## Architecture Overview

- **On-Premises (`192.168.56.0/24`):** Windows Server 2022 Domain Controller (`DC01`, `192.168.56.10`), Windows 11 Enterprise workstation (`WS01` in `Tier2`), and Kali Linux attacker/audit host (`KALI01`).
- **Hybrid Sync & Zero Trust:** Microsoft Entra Connect Sync (Password Hash Synchronization, `Tier1`/`Tier2` OU filtering, `Tier0` isolated on-prem), MFA/Passkeys, Conditional Access, and Privileged Identity Management (PIM).
- **Detection & SOAR:** Azure Arc + Azure Monitor Agent (AMA) with a custom XPath Data Collection Rule (DCR) streaming high-signal telemetry to Microsoft Sentinel, 4 scheduled KQL analytics rules, and a Logic App SOAR playbook (`revokeSignInSessions`).

---

## Project Walkthrough & Artifacts

1. [Configuration of VM & Isolated Lab Network](1.%20Configuration%20Of%20VM/Readme.md)
2. [Creation of Tiered OUs, Groups & Vulnerable Test Accounts](2.%20Creation%20Of%20OUs/Readme.md)
3. [Cloud Setup & Microsoft Entra ID P2 Licensing](3.%20Cloud%20Setup/Readme.md)
4. [Install & Configure Entra Connect Sync](4.%20Install%20Entra%20Connect%20Sync/Readme.md)
5. [Enabling Zero Trust (MFA, Conditional Access, PIM & WS01 Join)](5.%20Enabling%20Zero%20Trust/Readme.md)
6. [GPO Hardening & Advanced Audit Policy](6.%20GPO%20Hardening%20and%20Audit%20Policy/Readme.md)
7. [Adversary Emulation, BloodHound & Remediation](7.%20Adversary%20Emulation%20and%20BloodHound/Readme.md)
8. [Automated Python Hybrid Audit Scanner (LDAP + Graph API)](8.%20Python%20Audit%20Scanner/Readme.md)
9. [Microsoft Sentinel KQL Rules & Logic App SOAR Playbook](9.%20Sentinel%20KQL%20and%20Logic%20App%20SOAR/Readme.md)

---

## MITRE ATT&CK Coverage Matrix

| Technique                | ATT&CK ID                 | Emulation Tooling                  | Key Telemetry                                 | Remediation / Control                                         |
| :----------------------- | :------------------------ | :--------------------------------- | :-------------------------------------------- | :------------------------------------------------------------ |
| Kerberoasting            | `T1558.003`               | `impacket-GetUserSPNs` + `hashcat` | Event ID `4769` (`0x17`)                      | Enforce `AES128`/`AES256` + 32-char password / gMSA           |
| AS-REP Roasting          | `T1558.004`               | `impacket-GetNPUsers`              | Event ID `4768` (`PreAuthType: 0`)            | Enable Kerberos Pre-Authentication                            |
| DCSync                   | `T1003.006`               | `impacket-secretsdump`             | Event ID `4662` (`0x100` + Replication GUIDs) | Revoke `Replicating Directory Changes` ACLs + Domain SACL     |
| AD / Entra Enumeration   | `T1069.002` / `T1087.002` | `bloodhound-python` / `azurehound` | LDAP & Graph queries                          | Tier 0–2 Isolation GPO + Before/After BloodHound verification |
| OAuth / App Secret Abuse | `T1098.001` / `T1550.001` | `roadtx` / `roadrecon`             | Entra `AuditLogs`                             | Python Graph scanner + Sentinel KQL + Logic App SOAR          |
