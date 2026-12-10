import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Type(BaseModel):
    """
    simple type model, should only contain a type field
    """

    model_config = ConfigDict(extra="forbid")

    type: Literal["string", "number", "boolean", "integer"]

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

    name: str = Field(min_length=1, max_length=100)
    description: str
    parameters: dict[str, Type]
    returns: Type

    @model_validator(mode="after")
    def check_parameters(self) -> "FunctionDefinition":
        for name in self.parameters.keys():
            if not 1 <= len(name) <= 100:
                raise ValueError(
                    f"{name} has a length of {len(name)}, "
                    + "the length of the parameters' "
                    + "name must be between 1 and 100"
                )
        return self

    def __str__(self) -> str:
        """
        format the instance to a valid json
        so that the instance can easily be turned in a string
        """
        return json.dumps(self.model_dump(mode="json"))
