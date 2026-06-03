# Copilot Studio Client

This sample shows how to start a simple console chat with a Copilot Studio agent using a user interactive sign-in flow.

## Prerequisites

Before running the sample, make sure you have:

- [Python](https://www.python.org/) 3.10 or higher
- A Copilot Studio agent (or access to an existing one)
- A public client / native app registration in Microsoft Entra ID
- The `CopilotStudio.Copilots.Invoke` delegated permission assigned to that app

> Note: This sample uses the interactive user login flow. It does not require a secret or service principal.

## Authentication

The CopilotStudio Client requires a User Token to operate. For this sample, we are using a user interactive flow to get the user token for the application ID created above. Other flows are allowed.

> [!Important]
> The token is cached in the user machine in `.local_token_cache.json`

## Create an Agent in Copilot Studio

1. Create an Agent in [Copilot Studio](https://copilotstudio.microsoft.com)
    1. Publish your newly created Copilot
    2. Go to Settings => Advanced => Metadata and copy the following values, You will need them later:
        1. Schema name
        2. Environment Id

## Create an Application Registration in Entra ID

This step will require permissions to create application identities in your Azure tenant. For this sample, you will create a Native Client Application Identity, which does not have secrets.

1. Open https://portal.azure.com 
2. Navigate to Entra Id
3. Create a new App Registration in Entra ID 
    1. Provide a Name
    2. Choose "Accounts in this organization directory only"
    3. In the "Select a Platform" list, Choose "Public Client/native (mobile & desktop) 
    4. In the Redirect URI url box, type in `http://localhost` (**note: use HTTP, not HTTPS**)
    5. Then click register.
4. In your newly created application
    1. On the Overview page, Note down for use later when configuring the example application:
        1. The Application (client) ID
        2. The Directory (tenant) ID
    2. Go to API Permissions in `Manage` section
    3. Click Add Permission
        1. In the side panel that appears, Click the tab `API's my organization uses`
        2. Search for `Power Platform API`.
            1. *If you do not see `Power Platform API` see the note at the bottom of this section.*
        3. In the *Delegated permissions* list, choose `CopilotStudio` and Check `CopilotStudio.Copilots.Invoke`
        4. Click `Add permissions`
    3. Click Add Permission again
        1. Click on `Microsoft Graph`.
        2. In the *Delegated permissions* list, choose 'User' and Check `User.Read`
        3. Click `Add permissions` 
    4. (Optional) Click `Grant Admin consent for copilotsdk`

> [!TIP]
> If you do not see `Power Platform API` in the list of API's your organization uses, you need to add the Power Platform API to your tenant. To do that, goto [Power Platform API Authentication](https://learn.microsoft.com/power-platform/admin/programmability-authentication-v2#step-2-configure-api-permissions) and follow the instructions on Step 2 to add the Power Platform Admin API to your Tenant

## Configure the sample

1. Open the sample folder and edit `appsettings.config`.
2. Fill in the values under the `[copilotstudio]` section:

```ini
[copilotstudio]
environment_id=
schema_name=
tenant_id=
client_id=
direct_connect_url=
```

### Which values are required?

- `tenant_id` and `client_id` are always required.
- If you are using `direct_connect_url`, you can leave `environment_id` and `schema_name` blank.
- If you are not using `direct_connect_url`, you must provide both `environment_id` and `schema_name`.

### Recommended setup

1. Create and activate a virtual environment if you want an isolated Python environment.
2. Install dependencies:

```sh
pip install -r requirements.txt
```

3. Run the sample directly from this folder with the launcher script:

```sh
run_sample.cmd
```

You can also run it manually with:

```sh
python -m src.main
```

The sample will prompt you to sign in interactively and then start a console chat with your Copilot Studio agent.

## Notes

- The token cache is stored locally in `.local_token_cache.json`.
- The sample is designed to be easy to run and easy to adapt for manual testing.

## Further Reading

For more information on logging configuration, see the logging section in the Quickstart Agent sample README.
