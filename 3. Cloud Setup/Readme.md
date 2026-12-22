
### Creation of admin 

Sign in and open the **Microsoft Entra admin center**

In the Entra admin center, go to **Identity > Users > All users > New user > Create new user**.

Create a user like `admin@<your-tenant-name>.onmicrosoft.com`, go to **Assignments**, and give it the **Global Administrator** role.


![azure admin id creation](Images/azure%20admin%20id%20creation.png)



### Microsoft Entra ID P2 For PIM, Conditional Access

Open a private/incognito browser window, sign into [https://entra.microsoft.com](https://entra.microsoft.com) with that new `admin@....onmicrosoft.com` account, go to **Identity > Overview > Licenses > All products > Try / Buy**, and activate the **Microsoft Entra ID P2** 30-day free trial.


![license activation](Images/license%20activation.png)

Assign this subscription the admin account

![license assignment](Images/license%20assignment.png)

We can verify whether the account is licensed or not

![license verification](Images/license%20verification.png)