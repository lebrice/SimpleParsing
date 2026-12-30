import argparse
from collections.abc import Container
from copy import copy
from dataclasses import dataclass, field
from typing import Any, Union

import pytest

from simple_parsing import ArgumentParser, ConflictResolution

from .testutils import TestSetup, exits_and_writes_to_stderr, parametrize, raises, xfail


def test_multiple_at_same_dest_throws_error():
    @dataclass
    class SomeClass:
        a: int = 123

    parser = ArgumentParser()
    parser.add_arguments(SomeClass, "some_class")
    with raises(argparse.ArgumentError):
        parser.add_arguments(SomeClass, "some_class")


@xfail(reason="Not sure if this syntax should also be allowed...")
def test_multiple_append_syntax():
    @dataclass
    class SomeClass(TestSetup):
        a: int = 123

    c1, c2, c3 = SomeClass.setup_multiple(3, arguments="--a 1 --a 2 --a 3")
    assert c1.a == 1
    assert c2.a == 2
    assert c3.a == 3


@parametrize("num_instances", [1, 2, 5])
def test_parse_multiple_with_no_arguments_sets_default_value(
    num_instances: int, simple_attribute, silent
):
    some_type, passed_value, expected_value = simple_attribute

    @dataclass
    class SomeClass(TestSetup):
        a: some_type = expected_value  # type: ignore
        """Some docstring for attribute 'a'."""

    classes = SomeClass.setup_multiple(num_instances, "")
    assert len(classes) == num_instances
    for i in range(num_instances):
        c_i = classes[i]
        assert isinstance(c_i, SomeClass)
        assert c_i.a == expected_value
        assert isinstance(c_i.a, some_type)


@parametrize("num_instances", [1, 2, 5])
def test_parse_multiple_with_single_arg_value_sets_that_value_for_all_instances(
    num_instances: int,
    simple_attribute,
    silent,
):
    some_type, passed_value, expected_value = simple_attribute

    @dataclass
    class SomeClass(TestSetup):
        a: some_type = expected_value  # type: ignore
        """Some docstring for attribute 'a'."""

    classes = SomeClass.setup_multiple(num_instances, f"--a {passed_value}")

    assert len(classes) == num_instances
    for i in range(num_instances):
        c_i = classes[i]
        assert isinstance(c_i, SomeClass)
        assert c_i.a == expected_value
        assert isinstance(c_i.a, some_type)


@parametrize(
    "some_type, default_value,  passed_values",
    [
        (int, 123524, [1, 2, 3]),
        (float, 123.456, [4.5, -12.3, 9]),
        (str, "bob", ["random", "triceratops", "cocobongo"]),
        (bool, True, [False, True, False]),
    ],
)
def test_parse_multiple_with_provided_value_for_each_instance(
    some_type: type, default_value: Any, passed_values: list[Any], silent
):
    @dataclass
    class SomeClass(TestSetup):
        a: some_type = default_value  # type: ignore
        """Some docstring for attribute 'a'."""

    # TODO: maybe test out other syntaxes for passing in multiple argument values? (This looks a lot like passing in a list of values..)
    arguments = f"--a {' '.join(str(p) for p in passed_values)}"
    classes = SomeClass.setup_multiple(3, arguments)

    assert len(classes) == 3
    for i in range(3):
        c_i = classes[i]
        assert isinstance(c_i, SomeClass)
        assert c_i.a == passed_values[i]
        assert isinstance(c_i.a, some_type)


@parametrize("some_type", [int, float, str, bool])
def test_parse_multiple_without_required_arguments(some_type: type):
    @dataclass
    class SomeClass(TestSetup):
        a: some_type  # type: ignore
        """Some docstring for attribute 'a'."""

    with exits_and_writes_to_stderr():
        SomeClass.setup_multiple(2, "")


@parametrize("container_type", [list, tuple])
@parametrize("item_type", [int, float, str, bool])
def test_parse_multiple_without_required_container_arguments(
    container_type: type, item_type: type
):
    @dataclass
    class SomeClass(TestSetup):
        a: container_type[item_type]  # type: ignore
        """Some docstring for attribute 'a'."""

    with exits_and_writes_to_stderr("the following arguments are required:"):
        _ = SomeClass.setup_multiple(3, "")


@parametrize("container_type", [list, tuple])
@parametrize("item_type", [int, float, str, bool])
def test_parse_multiple_with_arg_name_without_arg_value(container_type: type, item_type: type):
    @dataclass
    class SomeClass(TestSetup):
        a: container_type[item_type]  # type: ignore
        """Some docstring for attribute 'a'."""

    with exits_and_writes_to_stderr("expected at least one argument"):
        _ = SomeClass.setup_multiple(3, "--a")


@parametrize("num_instances", [1, 2, 3, 5])
@parametrize(
    "container_type, default_value",
    [
        (list[str], ["1", "2", "3"]),
        (list[str], ["1", "2"]),
        (tuple[str, int], ("1", 2)),
        (list[Union[str, bool]], ["1", False]),
    ],
)
def test_parse_multiple_containers_default_value(
    num_instances: int,
    container_type: type[Container],
    default_value: Container,
    request: pytest.FixtureRequest,
):
    if num_instances == 1 and container_type == list[Union[str, bool]]:
        request.node.add_marker(xfail(reason="A single list uses the union as the argparse type"))

    @dataclass
    class SomeClass(TestSetup):
        a: container_type = field(default_factory=lambda: copy(default_value))  # type: ignore
        """Some docstring for attribute 'a'."""

    values = list(SomeClass.setup_multiple(num_instances))
    assert values == [SomeClass(default_value) for i in range(num_instances)]
    if isinstance(default_value, list):
        assert len({id(value.a) for value in values}) == num_instances


def test_merged_explicit_list_defaults_stay_separate():
    @dataclass
    class Config:
        sizes: list[int]

    parser = ArgumentParser(conflict_resolution=ConflictResolution.ALWAYS_MERGE)
    parser.add_arguments(Config, "first", default=Config([1, 2]))
    parser.add_arguments(Config, "second", default=Config([3, 4]))

    args = parser.parse_args([])
    assert args.first.sizes == [1, 2]
    assert args.second.sizes == [3, 4]
