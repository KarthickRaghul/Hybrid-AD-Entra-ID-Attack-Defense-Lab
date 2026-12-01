# Hybrid-AD-Entra-ID-Attack-Defense-Lab

## 1. [Configuring the Lab](1.%20Configuration%20Of%20VM/Readme.md)

### What have we done :
 
 - **Group Policy Management (GPOs) & Security Policies:** In **Phase 1, Step 5** and **Phase 2, Step 3**, you will create and apply real Group Policies to block Tier 0 admins from logging into lower-tier machines, turn on SMB Signing and LDAP Signing, and turn on Windows Security Auditing.
    
- **Joining Computers to a Domain (`WS01`):** You already installed Windows 11 Enterprise (`WS01`), and you will join it to `corp.local` so you can test Group Policies and run BloodHound session paths.

- **Service Accounts:** You already created `svc_sql` and `svc_legacy`, and in Phase 2 you will hack them (Kerberoasting & AS-REP Roasting) and then fix them using **Group Managed Service Accounts (gMSAs)** and AES encryption.
    
- **Permissions & Inheritance (ACLs):** You already edited domain ACL permissions for `it_backup` (DCSync rights), and in Phase 2 you will use **BloodHound** to visually see how permissions and inheritance create hidden attack paths.