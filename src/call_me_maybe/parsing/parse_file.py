import json
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", BaseModel, BaseModel)


def parse_file(filename: str, model: type[T]) -> list[T]:
    with open(filename, "r", encoding="utf8") as f:
        content = f.read()
    data = json.loads(content)
    if type(data) is not list:
        raise ValueError(f"'{filename}' must contain a list of dictionnary")
    return [model.model_validate(row) for row in data]
