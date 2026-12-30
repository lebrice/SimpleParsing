"""Tests for config-path option."""

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

import pytest

from simple_parsing import Serializable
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


class Color(Enum):
    RED = "r"
    BLUE = "b"


class StringColor(str, Enum):
    RED = "r"
    BLUE = "b"


@pytest.mark.parametrize("color_type", [Color, StringColor])
def test_config_path_roundtrips_enum_lists(tmp_path: Path, color_type):
    pytest.importorskip("yaml")

    @dataclass
    class Config(Serializable):
        colors: list[color_type] = field(default_factory=lambda: [color_type.RED])

    path = tmp_path / "colors.yaml"
    expected = Config(colors=[color_type.BLUE, color_type.RED])
    expected.save(path)
    loaded = parse(Config, args=["--config_path", str(path)], add_config_path_arg=True)
    assert loaded == expected
    assert loaded.colors[0] is color_type.BLUE

    override = parse(
        Config,
        args=["--config_path", str(path), "--colors", "RED"],
        add_config_path_arg=True,
    )
    assert override.colors == [color_type.RED]
    assert override.colors[0] is color_type.RED
