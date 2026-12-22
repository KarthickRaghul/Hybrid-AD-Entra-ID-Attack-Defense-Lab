### Download the Entra Connect Sync Installer

![Pasted image 20261201221001](Images/donwloading%20connect%20sync.png)

In the left sidebar, go to **Entra ID - Entra Connect - Connect Sync** (or search `Entra Connect` in the top search bar) and click **Download Connect Sync Agent** to save `AzureADConnect.msi`
### Launch Setup Using Customize (Not Express)

![Pasted image 20261201220732](Images/Express%20Settings%20page.png)

On the **Express Settings** screen, click **Customize** so you can block `Tier0` accounts from syncing to the cloud.

### Installing

![Pasted image 20261201221056](Images/Required%20components.png)

### Enable Password Hash Sync and Connect Both Directories

![Pasted image 20261201221124](Images/Password%20Hash%20Synchronisation.png)

In connect your directories add `corp.local`

![connect directories](Images/connect%20directories.png)

On **Connect your directories**, select `corp.local`, click **Add Directory**, choose **Create new AD account**, and enter `CORP\Administrator` with your local Domain Admin password.

![Pasted image 20261201221603](Images/AD%20Forest%20account.png)


On **Microsoft Entra sign-in configuration**, check **Continue without matching all UPN suffixes to verified domains** and click **Next**. 

![Pasted image 20261201221720](Images/Microsoft%20entra%20sign%20in.png)

### Sync Only Tier1 and Tier2 Folders

![Pasted image 20261201222016](Images/domain%20OU%20filtering.png)



>[!Note]
>Sometimes Entra Connect 2.6+ registers a certificate-backed Entra application during setup, which fails on fresh Windows Server 2022 VMs when TLS 1.2 is not forced for PowerShell/.NET, the system clock drifts out of sync with Azure, or an orphaned app registration was left behind from a failed attempt. So If fails use 
> ```powershell 
> Set-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\.NetFramework\v4.0.30319' -Name 'SchUseStrongCrypto' -Value '1' -Type DWord
Set-ItemProperty -Path 'HKLM:\SOFTWARE\Wow6432Node\Microsoft\.NetFramework\v4.0.30319' -Name 'SchUseStrongCrypto' -Value '1' -Type DWord
w32tm /resync /force
Test-NetConnection login.microsoftonline.com -Port 443
> ```
>
>The `w32tm` message can happens because `DC01` is the forest root PDC Emulator and defaults to its local CMOS clock until you point it to an external NTP server.
>```powershell
>w32tm /config /manualpeerlist:"time.windows.com,0x8 pool.ntp.org,0x8" /syncfromflags:manual /reliable:yes /update
net stop w32time
net start w32time
w32tm /resync /force
w32tm /query /status
>```


### Setup Success Message

![Pasted image 20261201224046](Images/Success%20image.png)


### Verification

![Verification](Images/Verification.png)