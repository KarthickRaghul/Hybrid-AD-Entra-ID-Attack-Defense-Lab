<#
.SYNOPSIS
    Grants the Microsoft Graph User.RevokeSessions.All application permission
    to the Logic App's System-Assigned Managed Identity.
#>

param(
    [Parameter(Mandatory = $true)]
    [string]$LogicAppManagedIdentityObjectId
)

Connect-MgGraph -Scopes "AppRoleAssignment.ReadWrite.All", "Application.Read.All"

$graphSp = Get-MgServicePrincipal -Filter "appId eq '00000300-0000-0000-c000-000000000000'"
$role = $graphSp.AppRoles | Where-Object { $_.Value -eq "User.RevokeSessions.All" }

New-MgServicePrincipalAppRoleAssignment `
    -ServicePrincipalId $LogicAppManagedIdentityObjectId `
    -PrincipalId $LogicAppManagedIdentityObjectId `
    -ResourceId $graphSp.Id `
    -AppRoleId $role.Id

Write-Host "[+] Assigned User.RevokeSessions.All to Logic App Managed Identity." -ForegroundColor Green
