import click
from click.testing import CliRunner


def test_version_option_uppercase():
    @click.command()
    @click.version_option(version="1.2.3", prog_name="MyCLI", uppercase=True)
    def cli():
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip() == "MYCLI, VERSION 1.2.3"


def test_version_option_default_case():
    @click.command()
    @click.version_option(version="1.2.3", prog_name="MyCLI", uppercase=False)
    def cli():
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip() == "MyCLI, version 1.2.3"
