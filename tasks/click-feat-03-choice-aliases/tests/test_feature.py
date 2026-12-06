import click
from click.testing import CliRunner

def test_choice_aliases():
    @click.command()
    @click.option("--mode", type=click.Choice(["fast", "slow"], aliases={"quick": "fast", "snail": "slow"}))
    def cli(mode):
        click.echo(mode)

    runner = CliRunner()
    result = runner.invoke(cli, ["--mode", "quick"])
    assert result.exit_code == 0
    assert result.output.strip() == "fast"

    result = runner.invoke(cli, ["--mode", "snail"])
    assert result.exit_code == 0
    assert result.output.strip() == "slow"

    result = runner.invoke(cli, ["--mode", "fast"])
    assert result.exit_code == 0
    assert result.output.strip() == "fast"

    result = runner.invoke(cli, ["--mode", "unknown"])
    assert result.exit_code != 0
