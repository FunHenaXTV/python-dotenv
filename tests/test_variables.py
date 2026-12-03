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


def test_parse_escaped_variable():
    assert list(parse_variables(r"a\${B}c")) == [
        Literal("a"),
        Literal("$"),
        Literal("{B}c"),
    ]


def test_escaped_variable_not_expanded(tmp_path):
    from dotenv import dotenv_values

    f = tmp_path / ".env"
    f.write_text("B=x\nA=\\${B}\nC=\"\\${B}\"\nD='\\${B}'\nE=${B}\n")
    assert dotenv_values(f) == {"B": "x", "A": "${B}", "C": "${B}", "D": "${B}", "E": "x"}
