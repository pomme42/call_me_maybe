import json

from pydantic import BaseModel, ConfigDict


class Prompt(BaseModel):
    """
    simple prompt model, should only contain a prompt field
    """

    model_config = ConfigDict(extra="forbid")
    prompt: str

    def __str__(self) -> str:
        """
        format the instance to a valid json
        so that the instance can easily be turned in a string
        """
        return json.dumps(self.model_dump(mode="json"))
