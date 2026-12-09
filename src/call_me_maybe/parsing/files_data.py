from pydantic import BaseModel, ConfigDict

from ..arguments import Arguments
from .function_definition import FunctionDefinition
from .parse_file import parse_file
from .prompt import Prompt


class FilesData(BaseModel):
    """
    contains the parsed content of both
    - the functions_definition file
    - the prompts file
    """

    model_config = ConfigDict(extra="forbid")

    functions_definition: list[FunctionDefinition]
    prompts: list[Prompt]

    @staticmethod
    def get_from_arguments(args: Arguments) -> "FilesData":
        """
        takes the arguments and parses the content of the
        functions_definition file and prompts file
        to get a list of function definitions
        and a list of prompts
        returns an instance of FilesData which contains those 2 fields

        raises an OSError if it fails to read one of the files
        raises an JSONDecodeError if it's not valid json
        raises a ValueError if it doesn't contain a list
        raises a ValidationError if the objects don't match the model
        """
        functions_definition = parse_file(
            args.functions_definition, FunctionDefinition
        )
        prompts = parse_file(args.input, Prompt)
        return FilesData(
            functions_definition=functions_definition, prompts=prompts
        )
