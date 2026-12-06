import click
from click.formatting import HelpFormatter

def test_help_formatter_write_json_summary():
    formatter = HelpFormatter()
    rows = [("--foo", "Foo option help"), ("--bar", "Bar option help")]
    json_output = formatter.write_json_summary(rows)
    import json
    parsed = json.loads(json_output)
    assert len(parsed) == 2
    assert parsed[0]["term"] == "--foo"
    assert parsed[0]["help"] == "Foo option help"
    assert parsed[1]["term"] == "--bar"
    assert parsed[1]["help"] == "Bar option help"
