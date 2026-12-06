Add a `deprecated: bool | str | None = None` keyword option to `click.option(...)` decorator that wraps the option callback to emit a `DeprecationWarning` when the option is invoked.
