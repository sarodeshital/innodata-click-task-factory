import click
from click.testing import CliRunner


def test_argument_transform():
    @click.command()
    @click.argument("val", transform=lambda x: x.upper())
    def cli(val):
        click.echo(val)

    runner = CliRunner()
    result = runner.invoke(cli, ["hello"])
    assert result.exit_code == 0
    assert result.output.strip() == "HELLO"


def test_argument_transform_with_callback():
    def my_callback(ctx, param, value):
        return value * 2

    @click.command()
    @click.argument("val", callback=my_callback, transform=lambda x: x + "!")
    def cli(val):
        click.echo(val)

    runner = CliRunner()
    result = runner.invoke(cli, ["ab"])
    assert result.exit_code == 0
    assert result.output.strip() == "abab!"
