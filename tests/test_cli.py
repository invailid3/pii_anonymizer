"""Тесты CLI."""

from click.testing import CliRunner

from pii.cli import main


def test_version_flag():
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "pii-anonymizer" in result.output
    assert "0.1.0" in result.output


def test_help_lists_commands():
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    for command in ("detect", "anonymize", "generate", "evaluate"):
        assert command in result.output


def test_detect_stub():
    runner = CliRunner()
    result = runner.invoke(main, ["detect", "--text", "Иванов Иван"])
    assert result.exit_code == 0
    assert "не реализована" in result.output


def test_anonymize_command_mask():
    runner = CliRunner()
    result = runner.invoke(main, ["anonymize", "--text", "Телефон +7 (912) 345-67-89.", "--mode", "mask"])
    assert result.exit_code == 0
    assert "+7 (912) 345-67-89" not in result.output
    assert "[ТЕЛЕФОН]" in result.output


def test_generate_command(tmp_path):
    runner = CliRunner()
    out = tmp_path / "gen.jsonl"
    result = runner.invoke(main, ["generate", "--n", "5", "--output", str(out)])
    assert result.exit_code == 0
    assert out.exists()
    lines = out.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 5
