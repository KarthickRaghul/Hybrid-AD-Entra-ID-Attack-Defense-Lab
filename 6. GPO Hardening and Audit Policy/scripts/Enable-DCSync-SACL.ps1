<#
.SYNOPSIS
    Configures a Domain-Root SACL on DC=corp,DC=local to audit DCSync replication
    extended rights (Event ID 4662) for Everyone.
#>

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
