import warnings
import click
from click.testing import CliRunner


def test_option_deprecated_flag():
    @click.command()
    @click.option("--old-opt", deprecated=True)
    def cli(old_opt):
        click.echo(f"val={old_opt}")

    runner = CliRunner()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        result = runner.invoke(cli, ["--old-opt", "hello"])
        assert result.exit_code == 0
        assert len(w) == 1
        assert issubclass(w[0].category, DeprecationWarning)
        assert "--old-opt" in str(w[0].message)


def test_option_deprecated_message():
    @click.command()
    @click.option("--custom-opt", deprecated="Custom deprecation message!")
    def cli(custom_opt):
        click.echo(f"val={custom_opt}")

    runner = CliRunner()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        result = runner.invoke(cli, ["--custom-opt", "123"])
        assert result.exit_code == 0
        assert len(w) == 1
        assert issubclass(w[0].category, DeprecationWarning)
        assert "Custom deprecation message!" in str(w[0].message)


def test_option_not_deprecated():
    @click.command()
    @click.option("--normal-opt")
    def cli(normal_opt):
        click.echo(f"val={normal_opt}")

    runner = CliRunner()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        result = runner.invoke(cli, ["--normal-opt", "abc"])
        assert result.exit_code == 0
        assert len(w) == 0
