import pytest

from dotenv.variables import Literal, Variable, parse_variables


@pytest.mark.parametrize(
    "value,expected",
    [
        ("", []),
        ("a", [Literal(value="a")]),
        ("${a}", [Variable(name="a", default=None)]),
        ("${a:-b}", [Variable(name="a", default="b")]),
        (
            "${a}${b}",
            [
                Variable(name="a", default=None),
                Variable(name="b", default=None),
            ],
        ),
        (
            "a${b}c${d}e",
            [
                Literal(value="a"),
                Variable(name="b", default=None),
                Literal(value="c"),
                Variable(name="d", default=None),
                Literal(value="e"),
            ],
        ),
    ],
)
def test_parse_variables(value, expected):
    result = parse_variables(value)

    assert list(result) == expected


@pytest.mark.parametrize(
    "value,escape,expected",
    [
        (r"\${a}", True, [Literal("$"), Literal("{a}")]),
        (
            r"x\${a}${b}",
            True,
            [Literal("x"), Literal("$"), Literal("{a}"), Variable("b", None)],
        ),
        (r"\${a}", False, [Literal("\\"), Variable("a", None)]),
    ],
)
def test_parse_variables_escape(value, escape, expected):
    assert list(parse_variables(value, escape=escape)) == expected
