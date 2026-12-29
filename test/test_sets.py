from dataclasses import dataclass
from typing import Optional

from simple_parsing import choice
from simple_parsing.helpers import set_field

from .testutils import TestSetup, raises_invalid_choice, raises_missing_required_arg


def test_set_and_list_arguments():
    @dataclass
    class Options(TestSetup):
        tags: set[str]
        names: list[str]

    with raises_missing_required_arg():
        Options.setup("--names a")

    options = Options.setup("--tags one two one --names one two one")
    assert options.tags == {"one", "two"}
    assert options.names == ["one", "two", "one"]


def test_set_defaults_and_empty_arguments():
    @dataclass
    class Options(TestSetup):
        ids: set[int] = set_field(42)
        tags: Optional[set[str]] = None

    assert Options.setup("") == Options(ids={42}, tags=None)
    assert Options.setup("--ids --tags") == Options(ids=set(), tags=set())
    assert Options.setup("--ids 1 2 1 --tags abc") == Options(ids={1, 2}, tags={"abc"})


def test_set_choices():
    @dataclass
    class Options(TestSetup):
        ids: set[int] = choice({"one": 1, "two": 2})

    assert Options.setup("--ids one one two").ids == {1, 2}
    with raises_invalid_choice():
        Options.setup("--ids one three")


def test_reused_set():
    @dataclass
    class Options(TestSetup):
        ids: set[int]

    first, second = Options.setup_multiple(2, "--ids [1,2]")
    assert first.ids == second.ids == {1, 2}
    assert first.ids is not second.ids

    first, second = Options.setup_multiple(2, "--ids 1 2")
    assert first.ids == {1}
    assert second.ids == {2}
