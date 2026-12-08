import json
from typing import Literal

from pydantic import BaseModel, ConfigDict


class Type(BaseModel):
    """
    simple type model, should only contain a type field
    """

    model_config = ConfigDict(extra="forbid")

    type: Literal["string", "number", "boolean"]

    def __str__(self) -> str:
        """
        format the instance to a valid json
        so that the instance can easily be turned in a string
        """
        return json.dumps(self.model_dump(mode="json"))


class FunctionDefinition(BaseModel):
    """
    Function Definition model,
    contains:
    - the name field for the name of the function
    - the description field for the description of the function
    - the parameters field for the parameters and their types
    - the return type
    """

    model_config = ConfigDict(extra="forbid")

    name: str
    description: str
    parameters: dict[str, Type]
    returns: Type

    def __str__(self) -> str:
        """
        format the instance to a valid json
        so that the instance can easily be turned in a string
        """
        return json.dumps(self.model_dump(mode="json"))
