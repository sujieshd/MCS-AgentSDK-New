# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.

"""Simple Copilot Studio chat sample with clear, readable startup logic."""

import asyncio
import configparser
import logging
from pathlib import Path

from msal import PublicClientApplication
from microsoft_agents.activity import ActivityTypes
from microsoft_agents.copilotstudio.client import ConnectionSettings, CopilotClient

from .local_token_cache import LocalTokenCache

# Configure the Microsoft Agents library logger once.
ms_agents_logger = logging.getLogger("microsoft_agents")
if not ms_agents_logger.handlers:
    ms_agents_logger.addHandler(logging.StreamHandler())
ms_agents_logger.setLevel(logging.INFO)

logger = logging.getLogger(__name__)

CONFIG_SECTION_NAME = "copilotstudio"
CONFIG_KEYS = (
    "environment_id",
    "schema_name",
    "tenant_id",
    "client_id",
    "direct_connect_url",
)
REQUIRED_CONFIG_KEYS = ("tenant_id", "client_id")
OPTIONAL_DIRECT_CONNECT_KEYS = ("environment_id", "schema_name")
TOKEN_SCOPES = ["https://api.powerplatform.com/.default"]

APPSETTINGS_PATH = Path(__file__).resolve().parent.parent / "appsettings.config"
TOKEN_CACHE_PATH = Path(__file__).resolve().parent.parent / ".local_token_cache.json"
TOKEN_CACHE = LocalTokenCache(str(TOKEN_CACHE_PATH))


def _load_appsettings() -> dict[str, str]:
    """Load and validate values from appsettings.config."""
    if not APPSETTINGS_PATH.exists():
        raise FileNotFoundError(f"Missing required config file: {APPSETTINGS_PATH}")

    parser = configparser.ConfigParser()
    parser.read(APPSETTINGS_PATH, encoding="utf-8")

    if CONFIG_SECTION_NAME not in parser:
        raise ValueError(
            f"Invalid appsettings.config: missing [{CONFIG_SECTION_NAME}] section."
        )

    section = parser[CONFIG_SECTION_NAME]
    values = {key: section.get(key, "").strip() for key in CONFIG_KEYS}

    missing = [key for key in REQUIRED_CONFIG_KEYS if not values[key]]
    if not values["direct_connect_url"]:
        missing.extend(key for key in OPTIONAL_DIRECT_CONNECT_KEYS if not values[key])

    if missing:
        raise ValueError(
            "Missing required config values in appsettings.config: "
            + ", ".join(missing)
        )

    return values


def acquire_token(app_client_id: str, tenant_id: str) -> str:
    """Acquire an access token using MSAL, with silent login first."""
    pca = PublicClientApplication(
        client_id=app_client_id,
        authority=f"https://login.microsoftonline.com/{tenant_id}",
        token_cache=TOKEN_CACHE,
    )

    response = None
    accounts = pca.get_accounts()
    if accounts:
        try:
            response = pca.acquire_token_silent(TOKEN_SCOPES, account=accounts[0])
        except Exception as exc:
            logger.warning("Silent token acquisition failed. Falling back to interactive login: %s", exc)

    if not response:
        response = pca.acquire_token_interactive(scopes=TOKEN_SCOPES)

    access_token = response.get("access_token")
    if not access_token:
        message = response.get("error_description") or response.get("error") or "unknown error"
        raise RuntimeError(f"Failed to acquire access token: {message}")

    return access_token


def create_client() -> CopilotClient:
    """Build the Copilot Studio client from appsettings.config."""
    settings = _load_appsettings()

    connection_settings = ConnectionSettings(
        environment_id=settings["environment_id"] or None,
        agent_identifier=settings["schema_name"] or None,
        direct_connect_url=settings["direct_connect_url"] or None,
        cloud=None,
        copilot_agent_type=None,
        custom_power_platform_cloud=None,
    )

    token = acquire_token(
        app_client_id=settings["client_id"],
        tenant_id=settings["tenant_id"],
    )

    return CopilotClient(connection_settings, token)


async def prompt_user(prompt: str) -> str:
    """Read a line from the console without blocking the event loop."""
    return await asyncio.to_thread(input, prompt)


def _print_message(reply) -> None:
    """Print a single message activity and any suggested actions."""
    print(f"\n{reply.text}")
    if reply.suggested_actions:
        for action in reply.suggested_actions.actions:
            print(f" - {action.title}")


async def start_conversation(copilot_client: CopilotClient) -> str:
    """Start a new conversation and return its id."""
    print("\nSuggested Actions:")
    conversation_id = None
    async for activity in copilot_client.start_conversation(True):
        if activity.text:
            print(activity.text)
        if activity.conversation:
            conversation_id = activity.conversation.id

    if not conversation_id:
        raise RuntimeError("Failed to start conversation: no conversation id returned.")
    return conversation_id


async def chat_loop(copilot_client: CopilotClient, conversation_id: str) -> None:
    """Run the interactive question/answer loop until the user exits."""
    while True:
        try:
            query = (await prompt_user("\n>>>: ")).strip()
        except (EOFError, KeyboardInterrupt, asyncio.CancelledError):
            print("\nExiting...")
            return

        if not query:
            continue

        if query.lower() in {"exit", "quit"}:
            print("Exiting...")
            return

        async for reply in copilot_client.ask_question(query, conversation_id):
            if reply.type == ActivityTypes.message:
                _print_message(reply)
            elif reply.type == ActivityTypes.end_of_conversation:
                print("\nEnd of conversation.")
                return


async def main() -> None:
    """Start the Copilot Studio conversation and enter the chat loop."""
    copilot_client = create_client()
    conversation_id = await start_conversation(copilot_client)
    await chat_loop(copilot_client, conversation_id)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, asyncio.CancelledError):
        print("\nExiting...")
