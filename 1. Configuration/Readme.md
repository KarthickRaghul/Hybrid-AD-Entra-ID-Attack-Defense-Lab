### Step 1:

Install all the ISO
1. Windows 2022 Server
2. Windows 11 Enterprice
3. Kali Linux / Black Arch

---
### Step 2:

I configured it using QEMU with the following enabled 

>[!INFO]  
> To enable **Secure Boot** on a QEMU/KVM virtual machine in `virt-manager`, you must configure the VM to use a **UEFI firmware image with Secure Boot (`secboot`) support** instead of the default Legacy BIOS.

**Configuring Secure Boot and TPM**

**1.Install the OVMF UEFI Firmware Package:**

- **Arch Linux:** `sudo pacman -S edk2-ovmf swtpm `

**2.Customize Configuration Before Installing:**

On **Step 5 of 5** (the final summary screen before clicking Finish) while installing win 11 server, check the box labeled **"Customize configuration before install"**, then click **Finish**.

**3.Select UEFI + Secure Boot Firmware:**

In the left sidebar of the hardware configuration window, select **Overview**. Under **Hypervisor Details**, locate the **Firmware** dropdown menu and select an option containing both **UEFI** and **secboot** (for example: `UEFI x86_64: /usr/share/edk2/x64/OVMF_CODE.secboot.4m.fd` or `OVMF_CODE_4M.secboot.fd`). Click **Apply** in the bottom right.

**4.Verify Chipset and Add TPM 2.0:**

Confirm on the **Overview** tab that **Chipset** is set to **Q35** (Secure Boot requires Q35 rather than i440FX). Next, click **Add Hardware** at the bottom left, select **TPM**, ensure **Model** is `CRB` and **Version** is `2.0`, and click **Finish**.

**5.Begin Installation:**

Click **Begin Installation** at the top-left corner of the configuration window to boot the Windows installer with UEFI Secure Boot and TPM 2.0 active.

![VM info](Configuration/VM%20info.png)


---

### Step 3 - Setting Up the Lab Networking

**Create the lab-isolated virtual network**

In the main `virt-manager` window, go to **Edit > Connection Details > Virtual Networks**. Click the **`+`** button at the bottom left, name it `lab-isolated`, set **Mode** to **Isolated**, type `192.168.56.0/24` for the IPv4 network, uncheck **Enable DHCPv4**, and click **Finish**. 

Keep your existing **NIC** connected to `default` (this gives `DC01` internet access), then click **Add Hardware** at the bottom left, choose **Network**, pick `lab-isolated` from the Network source dropdown, and click **Finish**.

![network config in vm](Configuration/network%20config%20in%20vm.png)

**Set the Static IP on Ethernet 2**

![network config in server](Configuration/network%20configuration.png)


>[!Note]
>To Use Two way clipboard between normal OS and VM OS , We need to install a tool called [spice space](https://www.spice-space.org/download.html)


### Step 4 

**3.Install Active Directory and DNS:** Administrator PowerShell.

Click the Windows **Start** button, type `PowerShell`, right-click **Windows PowerShell**, and click **Run as administrator**. Paste and run these two commands one after the other:

```powershell
Install-WindowsFeature -Name AD-Domain-Services, DNS -IncludeManagementTools
```

```powershell
Install-ADDSForest -DomainName "corp.local" -DomainNetbiosName "CORP" -InstallDns:$true -Force:$true
```

**Set DNS Forwarders after the restart**

```PowerShell
Add-DnsServerForwarder -IPAddress 1.1.1.1, 8.8.8.8
```
