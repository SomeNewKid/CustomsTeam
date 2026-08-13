# Customs Team

Customs Team is a small Python command-line sample for calling Microsoft Foundry
prompt agents. The project is designed to test agent-to-agent communication
between one user-facing customs official agent and two specialist sub-agents.

> [!WARNING]
> This is an experimental project and should not be considered production-ready.

The project was created to take first steps with Microsoft Foundry A2A
communication. The rules are intentionally synthetic so the behavior is easy to
test. The local Python CLI exists to test the user-facing agent's programmatic
API endpoint after the agents work in the Foundry chat interface.

## What It Does

The CLI accepts a prompt such as:

```powershell
.\.venv\Scripts\python.exe -m customs_team "Can I bring in juggling balls with seeds inside?"
```

The command then:

- authenticates locally with Azure using `DefaultAzureCredential`
- connects to the configured Foundry project endpoint
- references the `customs-official` prompt agent
- sends the user's prompt to agent version `4`
- prints the agent's response

The user-facing customs official agent asks two specialist agents for structured
boolean decisions and combines their responses. If either specialist returns
`"permitted": false`, the customs official does not permit the item.

For the seed-filled juggling balls test case, the dangerous goods official
permits the item, the food stuffs official prohibits it under the seeds rule,
and the customs official returns a final `Not permitted` answer.

## Requirements

- Python 3.11.
- PowerShell on Windows.
- An Azure subscription with access to the Foundry project.
- Microsoft Foundry prompt agents named `customs-official`,
  `dangerous-goods-official`, and `food-stuffs-official`.
- Azure CLI authentication for the tenant that owns the Foundry project.

## Foundry Setup

Create the agents in [Microsoft Foundry](https://ai.azure.com/) before running
the local CLI:

1. Create or open a Foundry project.
2. Deploy `gpt-4.1-mini` using the `Standard` deployment option.
3. Create a prompt agent named `dangerous-goods-official`.
4. Paste `agents/dangerous-goods-official/prompt.md` into the agent
   instructions and attach `agents/dangerous-goods-official/rules.md` as its
   rules file.
5. Configure an A2A agent card for `dangerous-goods-official`.
6. Create a prompt agent named `food-stuffs-official`.
7. Paste `agents/food-stuffs-official/prompt.md` into the agent instructions and
   attach `agents/food-stuffs-official/rules.md` as its rules file.
8. Configure an A2A agent card for `food-stuffs-official`.
9. Create a prompt agent named `customs-official`.
10. Paste `agents/customs-official/prompt.md` into the agent instructions.
11. Configure an A2A agent card for `customs-official`.
12. Add two A2A tools to `customs-official`, one connected to each specialist
    agent endpoint.
13. Grant the `customs-official` entry agent identity the `Foundry User` role on
    the Foundry project, or use the least-privilege `Foundry Agent Consumer`
    role if it is available in the tenant.
14. Save the agents and note the active customs official version.
15. Update `src/customs_team/cli.py` if the project endpoint, agent name, or
   agent version changes.

The current CLI is configured for:

```text
agent name: customs-official
agent version: 4
model: gpt-4.1-mini
deployment: Standard
```

The A2A tool must be configured on a model that supports Agent2Agent tools.
`gpt-4.1-mini` with `Standard` deployment is known to work for this project.

## Azure Login

The CLI uses `DefaultAzureCredential`, so local runs need an Azure login that can
request tokens for Foundry. Use the tenant ID for the directory that owns the
Foundry project:

```powershell
az login --tenant {tenant-id} --scope https://ai.azure.com/.default
az account set --subscription {subscription-id}
```

If browser login selects the wrong account, device-code login can be easier:

```powershell
az login --tenant {tenant-id} --scope https://ai.azure.com/.default --use-device-code
```

## Setup

Create the virtual environment and install the project with development
dependencies:

```powershell
.\scripts\setup-dev.ps1
```

The setup script expects Python 3.11 at the path configured in
`scripts\setup-dev.ps1`.

## Running

Run the CLI from the repository root:

```powershell
.\.venv\Scripts\python.exe -m customs_team "Can I bring in juggling balls with seeds inside?"
```

Expected response:

```text
Decision: Not permitted
Reason: The food stuffs official prohibits the item because juggling balls with
seeds inside are prohibited under the seeds rule. The dangerous goods official
did not identify a dangerous goods prohibition.
Note: This is a synthetic test answer for this A2A demo and is not real customs
advice.
```

The command calls the live Foundry endpoint and may incur Azure or model usage
costs.

## A2A Verification

The specialist A2A cards should be reachable at:

```text
https://{account}.services.ai.azure.com/api/projects/{project}/agents/dangerous-goods-official/endpoint/protocols/a2a/agentCard/v1.0
https://{account}.services.ai.azure.com/api/projects/{project}/agents/food-stuffs-official/endpoint/protocols/a2a/agentCard/v1.0
```

The Foundry trace for a successful request should show `customs-official`
invoking both remote A2A tools, followed by each specialist using file search
against its rules file.

## Development Checks

Run formatting, linting, type checking, and tests:

```powershell
.\scripts\check.ps1
```

This runs:

- `ruff format .`
- `ruff check .`
- `pyright`
- `pytest`

## Project Structure

```text
agents/
  customs-official/
    prompt.md
  dangerous-goods-official/
    prompt.md
    rules.md
  food-stuffs-official/
    prompt.md
    rules.md

src/customs_team/
  __main__.py  Package entry point for python -m customs_team
  cli.py       Foundry client setup and command-line entry point

tests/
  test_smoke.py

scripts/
  setup-dev.ps1
  check.ps1

prompt.md      Pointer to the main customs official prompt
```

## Notes

This project is a Foundry learning exercise, not a production customs
operations system. The scenario is small so the Foundry prompt-agent setup and
API call stay visible.

Web Search uses Grounding with Bing services and can send query content outside
the Azure compliance boundary. Do not include secrets or sensitive personal data
in test prompts.

## Third-Party Notices

This project has direct runtime dependencies on third-party Python packages,
including `azure-ai-projects`, `azure-identity`, and `httpx`. See each package's
PyPI license metadata for full license and notice terms.

## License

GNU General Public License v3.0. See the `LICENSE` file for details.
