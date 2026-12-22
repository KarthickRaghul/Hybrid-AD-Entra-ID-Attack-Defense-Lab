<#
.SYNOPSIS
    Remediates Phase 2 AD vulnerabilities:
    1. Enforces AES128/AES256 and sets a 32-char password on svc_sql (Kerberoasting fix).
    2. Re-enables Kerberos Pre-Authentication on svc_legacy (AS-REP Roasting fix).
    3. Revokes DCSync extended rights from it_backup (DCSync fix).
#>

Import-Module ActiveDirectory

# 1. Remediate svc_sql (AES-only encryption + strong random 32-char password)
$rngChars = -join ((33..126) | Get-Random -Count 32 | ForEach-Object { [char]$_ })
$newPass = ConvertTo-SecureString $rngChars -AsPlainText -Force
Set-ADAccountPassword -Identity "svc_sql" -Reset -NewPassword $newPass
Set-ADUser -Identity "svc_sql" -KerberosEncryptionType AES128, AES256
Write-Host "[+] svc_sql hardened: AES128/AES256 enforced and password rotated." -ForegroundColor Green

# 2. Remediate svc_legacy (Enable Kerberos Pre-Authentication)
Set-ADAccountControl -Identity "svc_legacy" -DoesNotRequirePreAuth $false
Write-Host "[+] svc_legacy hardened: Kerberos Pre-Authentication re-enabled." -ForegroundColor Green

# 3. Remediate it_backup (Revoke DCSync replication rights from domain root)
$domainDN = (Get-ADDomain).DistinguishedName
$adPath = "AD:$domainDN"
$acl = Get-Acl -Path $adPath
$sid = (Get-ADUser -Identity "it_backup").SID

$replicationGuids = @(
    [GUID]"1131f6aa-9c07-11d1-f79f-00c04fc2dcd2",
    [GUID]"1131f6ad-9c07-11d1-f79f-00c04fc2dcd2"
)

foreach ($rule in @($acl.Access)) {
    if ($rule.IdentityReference.Translate([System.Security.Principal.SecurityIdentifier]) -eq $sid -and
        $replicationGuids -contains $rule.ObjectType) {
        $acl.RemoveAccessRule($rule) | Out-Null
    }
}

Set-Acl -Path $adPath -AclObject $acl
Write-Host "[+] it_backup hardened: DCSync replication ACLs revoked." -ForegroundColor Green
