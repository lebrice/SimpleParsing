"""Tests for config-path option."""

import json
from dataclasses import dataclass
from pathlib import Path

import pytest

from simple_parsing.parsing import ArgumentParser, parse


@dataclass
class BarConf:
    foo: str


@pytest.mark.parametrize(
    "conf_arg_name", ["config-file", "config_file", "foo.bar.baz?", "bob bob bob"]
)
def test_config_path_arg(tmp_path: Path, conf_arg_name: str):
    """Test config_path with valid strings."""
    # Create config file
    conf_path = tmp_path / "foo.yml"
    with conf_path.open("w") as f:
        json.dump({"foo": "bee"}, f)

    # with pytest.raises(ValueError):
    parser = ArgumentParser(BarConf, add_config_path_arg=conf_arg_name)
    args = parser.parse_args([f"--{conf_arg_name}", str(conf_path)])
    print(args)


@pytest.mark.parametrize(
    "conf_arg_name",
    [
        "-------",
    ],
)
def test_pass_invalid_value_to_add_config_path_arg(tmp_path: Path, conf_arg_name: str):
    """Test config_path with invalid strings."""
    # Create config file
    conf_path = tmp_path / "foo.yml"
    with conf_path.open("w") as f:
        json.dump({"foo": "bee"}, f)

    parser = ArgumentParser(BarConf, add_config_path_arg=conf_arg_name)
    # NOTE: argparse raises a TypeError instead of a ValueError starting with Python 3.14.
    with pytest.raises((ValueError, TypeError)):
        parser.parse_args([f"--{conf_arg_name}", str(conf_path)])


def test_config_path_same_as_dst_error():
    """Raise an error if add_config_path_arg and dest are the equal."""
    with pytest.raises(ValueError, match="`add_config_path_arg` cannot be the same as `dest`."):
        parse(BarConf, dest="boo", add_config_path_arg="boo")


@dataclass
class TwoFieldConf:
    name: str = "hi"
    count: int = 1


def test_repeated_config_path_arg_keeps_every_file(tmp_path: Path):
    """Repeating --config_path must not silently drop earlier files."""
    first = tmp_path / "first.json"
    first.write_text(json.dumps({"name": "from-first"}))
    second = tmp_path / "second.json"
    second.write_text(json.dumps({"count": 7}))

    conf = parse(
        TwoFieldConf,
        args=["--config_path", str(first), "--config_path", str(second)],
        add_config_path_arg=True,
    )
    assert conf.name == "from-first"
    assert conf.count == 7


def test_single_config_path_arg_with_two_files(tmp_path: Path):
    first = tmp_path / "first.json"
    first.write_text(json.dumps({"name": "from-first"}))
    second = tmp_path / "second.json"
    second.write_text(json.dumps({"count": 7}))

    conf = parse(
        TwoFieldConf,
        args=["--config_path", str(first), str(second)],
        add_config_path_arg=True,
    )
    assert conf.name == "from-first"
    assert conf.count == 7
