"""Command-line interface for the application."""

from __future__ import annotations

import sys
from typing import Any

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

_ENDPOINT = (
    "https://somenewkid-9758-resource.services.ai.azure.com/api/projects/"
    "somenewkid-9758"
)
_AGENT_NAME = "customs-official"
_AGENT_VERSION = "4"


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    prompt = _get_prompt(argv)
    if not prompt:
        example = "Can I bring in juggling balls with seeds inside?"
        usage = f'Usage: python -m customs_team "{example}"'
        raise SystemExit(usage)

    response_text = ask_agent(prompt)
    print(response_text)
    return 0


def ask_agent(prompt: str) -> str:
    """Send a prompt to the configured Foundry prompt agent."""
    project_client = AIProjectClient(
        endpoint=_ENDPOINT,
        credential=DefaultAzureCredential(),
    )
    openai_client = project_client.get_openai_client()

    return _create_response(openai_client, prompt)


def _get_prompt(argv: list[str] | None = None) -> str:
    args = sys.argv[1:] if argv is None else argv
    return " ".join(args).strip()


def _create_response(openai_client: Any, prompt: str) -> str:
    response = openai_client.responses.create(
        input=[{"role": "user", "content": prompt}],
        extra_body={
            "agent_reference": {
                "name": _AGENT_NAME,
                "version": _AGENT_VERSION,
                "type": "agent_reference",
            }
        },
    )

    return response.output_text
