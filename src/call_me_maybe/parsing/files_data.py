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
    def check_if_double_function_name(
        functions_definition: list[FunctionDefinition],
    ) -> None:
        visited = set()
        for function in functions_definition:
            if function.name in visited:
                raise ValueError(f"{function.name} occurs at least twice")
            visited.add(function.name)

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
        raises a ValueError if it doesn't contain a list, has at least
            twice the same function name or doesn't contain
            any function definition
        raises a ValidationError if the objects don't match the model
        """
        functions_definition = parse_file(
            args.functions_definition, FunctionDefinition
        )
        if not functions_definition:
            raise ValueError(
                f"{args.functions_definition} doesn't "
                + "contain any function definition"
            )
        FilesData.check_if_double_function_name(functions_definition)
        prompts = parse_file(args.input, Prompt)
        return FilesData(
            functions_definition=functions_definition, prompts=prompts
        )
