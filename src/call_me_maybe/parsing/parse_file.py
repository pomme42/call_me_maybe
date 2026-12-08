import json
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def get_file_content(filename: str) -> str:
    """
    takes a filename
    and returns its content
    assumes utf8 encoding

    raises an OSError if it fails
    """
    with open(filename, "r", encoding="utf8") as f:
        return f.read()


def parse_file(filename: str, model: type[T]) -> list[T]:
    """
    takes a filename and a pydantic model class,
    reads the content of the file and parses it into
    a list of instances of the given model class
    assumes the file to be a valid json file with a list of object
    matching the requirements of the model

    raises an OSError if it fails to read the file
    raises an JSONDecodeError if it's not valid json
    raises a ValueError if it doesn't contain a list
    raises a ValidationError if the objects don't match the model
    """
    content = get_file_content(filename)
    data = json.loads(content)
    if type(data) is not list:
        raise ValueError(f"'{filename}' must contain a list of dictionnary")
    return [model.model_validate(row) for row in data]
