- **Active Directory Domain Services (AD DS):** Think of AD as a central phonebook and security guard for a company. Instead of creating a separate username and password on every laptop and server, AD stores all user accounts, computers, and permissions in one central database on `DC01`.
    
- **Domain Controller (DC):** The server running AD DS. Whenever someone logs into a company computer, that computer asks the Domain Controller (`DC01`) to check the password and issue a login pass (a **Kerberos ticket**). Because `DC01` holds every password hash in the company, attackers make it their #1 target (this is why we call `DC01` a **Tier 0** asset).
    
- **Why DNS is required with AD:** Active Directory cannot work without DNS. When a laptop wants to log in, it uses DNS SRV records to find out _"Which IP address is the Domain Controller?"_ That is why we install DNS directly on `DC01` and set `DC01`'s own Preferred DNS to `127.0.0.1` (itself).
    
- **Why `.local` (`corp.local`):** In a real company, Microsoft recommends using a real public subdomain (like `ad.company.com`) so it matches cloud domains cleanly. In home labs, we use `corp.local` so our lab DNS never accidentally talks to real internet servers.

- **Organizational Units (OUs):** Think of OUs as folders inside Active Directory. Instead of dumping 500 users and computers into one messy list, companies organize them into folders so they can apply different security rules (Group Policies) to each folder.
    
- **The Tier 0 / Tier 1 / Tier 2 Security Model:** In a real company, if a regular employee's laptop gets hacked, the hacker shouldn't be able to steal the Domain Admin's password from that laptop. So we split the company into three security levels:
    
    - **Tier 0 (Highest Security):** Domain Controllers, Domain Admins, and Cloud Sync servers. Only Tier 0 admins can log into Tier 0 machines.
        
    - **Tier 1 (Medium Security):** Company app servers and database servers.
        
    - **Tier 2 (Lowest Security):** Employee laptops and workstations (like `WS01`).
        
- **Why we create 3 "broken" accounts on purpose:** To learn how attackers hack Active Directory in Phase 2, our script intentionally creates three classic security mistakes:
    
    1. **`svc_sql` (Kerberoasting target):** A service account with a weak password (`Password123!`) and a Service Principal Name (SPN) attached. Any normal user in the company can ask `DC01` for this account's login ticket and crack its password offline on Kali Linux.
        
    2. **`svc_legacy` (AS-REP Roasting target):** An account where "Kerberos Pre-Authentication" is turned off (`DoesNotRequirePreAuth = $true`). An attacker doesn't even need a password to ask `DC01` for a crackable hash for this user.
        
    3. **`it_backup` (DCSync target):** A Tier 1 backup user that was accidentally given "Directory Replication" permissions on the whole domain. This lets the user pretend to be a Domain Controller and download every password hash in `corp.local`.

- **What is a Hybrid Identity?** Right now, your users (`it_backup`, `svc_sql`) only exist on your local server (`DC01`). In real companies, employees use both local computers and cloud apps (Microsoft 365, Azure, Teams). Connecting your local Active Directory to **Microsoft Entra ID** creates a **Hybrid Identity**—so users can log into both local machines and cloud apps with the **same username and password**.
    
- **How Password Hash Sync (PHS) works safely:** Entra Connect Sync does **not** send your real passwords to the cloud. Instead, it reads the password's scrambled fingerprint (NTLM hash) from `DC01`, scrambles it a second time using heavy encryption (SHA-256 + PBKDF2 with 1,000 rounds), and sends only that double-scrambled hash to Microsoft's cloud.
    
- **Why we NEVER sync Tier 0 accounts:** If a hacker breaks into your cloud account, they shouldn't be able to take over your local Domain Controller. So when we configure the sync tool, we **only sync `Tier1` and `Tier2` folders** and block `Tier0` (and Domain Admins) from ever going to the cloud.
    
- **Important 2026 Platform Rule:** Microsoft is retiring legacy login methods for Entra Connect Sync in April 2027, so you must download the installer directly from the **Microsoft Entra admin center** (`v2.6.84.0` or newer, such as `v2.6.92.0`) and use **Application-Based Authentication** during setup.