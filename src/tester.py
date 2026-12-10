import json
import re
import sys
from math import sqrt
from typing import Any, Callable

from pydantic import BaseModel, ConfigDict, ValidationError

from call_me_maybe.parsing import parse_file


def fn_add_numbers(a: float, b: float) -> float:
    """
    add two numbers and return the result
    """
    return a + b


def fn_greet(name: str) -> str:
    """
    greets someone by saying hello then their name
    doesn't print but return the expected string
    """
    return f"hello {name}"


def fn_reverse_string(s: str) -> str:
    """
    reverses the string given as an argument
    and returns it
    """
    return s[::-1]


def fn_get_square_root(a: float) -> float:
    """
    returns the square root of a number
    """
    return sqrt(a)


def fn_substitute_string_with_regex(
    source_string: str, regex: str, replacement: str
) -> str:
    """
    substitue every occurent that matches the regex pattern in
    source_string with replacement
    """
    return re.sub(regex, replacement, source_string)


class Output(BaseModel):
    """
    output model,
    contains:
    - the prompt field for the prompt
    - the name field for the name of the function to call
    - the parameters field for the parameters and their values
    """

    model_config = ConfigDict(extra="forbid")

    prompt: str
    name: str
    parameters: dict[str, str | float | bool]

    def __str__(self) -> str:
        """
        format the instance to a valid json
        so that the instance can easily be turned in a string
        """
        return json.dumps(self.model_dump(mode="json"))


def test() -> None:
    """
    function for testing
    doesn't take or returns anything
    """
    file_path = "data/output/function_calls.json"
    try:
        outputs = parse_file(file_path, Output)
    except ValidationError as e:
        for error in e.errors():
            print(
                f"{type(e).__name__}: {error['loc'][0]} ({error['input']}): "
                + f"{error['msg']}",
                file=sys.stderr,
            )
        exit(1)
    except (json.JSONDecodeError, OSError, ValueError) as e:
        print(e, file=sys.stderr)
        exit(1)

    functions: dict[str, Callable[..., Any]] = {
        "fn_add_numbers": fn_add_numbers,
        "fn_greet": fn_greet,
        "fn_reverse_string": fn_reverse_string,
        "fn_get_square_root": fn_get_square_root,
        "fn_substitute_string_with_regex": fn_substitute_string_with_regex,
    }

    expectations = [
        5.0,
        610.0,
        fn_greet("shrek"),
        fn_greet("john"),
        "olleh",
        "dlrow",
        4.0,
        12.0,
        "Hello NUMBERS I'm NUMBERS years old",
        "Pr*gr*mm*ng *s f*n",
        "The dog sat on the mat with another dog",
    ]
    for output, expected in zip(outputs, expectations):
        try:
            function: Callable[..., Any] = functions[output.name]
        except Exception as e:
            print(f"failed to find function: {e}")
        try:
            result: Any = function(*output.parameters.values())
        except Exception as e:
            print(
                f"running {function.__name__} with the following parameters:",
                end=" ",
            )
            print(*output.parameters.values())
            print(f"got error: {e}")
            continue
        if result == expected:
            print("OK")
        else:
            print(f"KO, expected {expected} but got {output}")


if __name__ == "__main__":
    try:
        test()
    except KeyboardInterrupt:
        print("KeyboardInterrupt")
