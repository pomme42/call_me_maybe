import json

from pydantic import BaseModel, ConfigDict


class Type(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: str

    def __str__(self) -> str:
        return json.dumps(self.model_dump(mode="json"))


class FunctionDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    description: str
    parameters: dict[str, Type]
    returns: Type

    def __str__(self) -> str:
        return json.dumps(self.model_dump(mode="json"))
