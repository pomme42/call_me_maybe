import json

from pydantic import BaseModel, ConfigDict


class Prompt(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: str

    def __str__(self) -> str:
        return json.dumps(self.model_dump(mode="json"))
