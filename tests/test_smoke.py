"""Smoke tests for the command-line interface."""

from types import SimpleNamespace

import customs_team.cli as cli


class _Responses:
    def __init__(self) -> None:
        self.input = None
        self.extra_body = None

    def create(self, input, extra_body):  # noqa: A002
        self.input = input
        self.extra_body = extra_body
        return SimpleNamespace(output_text="The agent answered.")


class _OpenAIClient:
    def __init__(self) -> None:
        self.responses = _Responses()


def test_cli_sends_user_prompt_to_agent(monkeypatch, capsys) -> None:
    """Verify the CLI sends the provided prompt to the configured agent."""
    openai_client = _OpenAIClient()
    prompt = "Can I bring in juggling balls with seeds inside?"

    def fake_ask_agent(prompt: str) -> str:
        assert prompt == "Can I bring in juggling balls with seeds inside?"
        return cli._create_response(openai_client, prompt)

    monkeypatch.setattr(cli, "ask_agent", fake_ask_agent)

    exit_code = cli.main([prompt])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out == "The agent answered.\n"
    assert openai_client.responses.input == [{"role": "user", "content": prompt}]
    assert openai_client.responses.extra_body == {
        "agent_reference": {
            "name": "customs-official",
            "version": "4",
            "type": "agent_reference",
        }
    }
