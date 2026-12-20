from dataclasses import dataclass, make_dataclass
from string import ascii_letters

from simple_parsing import ArgumentParser, DashVariant, NestedMode
from simple_parsing.conflicts import ConflictResolutionError


def test_many_shared_nested_fields():
    SubConfig = make_dataclass("SubConfig", [(name, int, 1) for name in ascii_letters])

    @dataclass
    class MainConfig:
        config_1: SubConfig
        config_2: SubConfig

    parser = ArgumentParser(
        add_option_string_dash_variants=DashVariant.DASH,
        nested_mode=NestedMode.WITHOUT_ROOT,
    )
    parser.add_arguments(MainConfig, "args")
    try:
        config = parser.parse_args([]).args
    except ConflictResolutionError as exc:
        raise AssertionError("All 52 fields can be distinguished by their parent names") from exc

    assert config == MainConfig(SubConfig(), SubConfig())
