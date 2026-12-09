import json
import sys

from llm_sdk import Small_LLM_Model
from pydantic import ValidationError

from call_me_maybe.arguments import Arguments
from call_me_maybe.generation.generate_function_name import generate_dict
from call_me_maybe.parsing import FilesData


def get_arguments() -> Arguments:
    try:
        return Arguments.get_from_argv(sys.argv[1:])
    except ValueError as e:
        print(
            f"{type(e).__name__}: failed to parse arguments: {e}",
            file=sys.stderr,
        )
        exit(1)
    except ValidationError as e:
        for error in e.errors():
            print(
                f"{type(e).__name__}: {error['loc'][0]} ({error['input']}): "
                + f"{error['msg']}",
                file=sys.stderr,
            )
        exit(1)


def get_files_data(arguments: Arguments) -> FilesData:
    try:
        return FilesData.get_from_arguments(arguments)
    except (OSError, json.JSONDecodeError, ValueError) as e:
        print(
            f"{type(e).__name__}: {e}",
            file=sys.stderr,
        )
        exit(1)
    except ValidationError as e:
        for error in e.errors():
            print(
                f"{type(e).__name__}: {error['loc'][0]} ({error['input']}): "
                + f"{error['msg']}",
                file=sys.stderr,
            )
        exit(1)


def main() -> None:
    llm = Small_LLM_Model()
    arguments = get_arguments()
    files_data = get_files_data(arguments)
    for prompt in files_data.prompts:
        result = generate_dict(
            llm,
            prompt.prompt.replace('"', '\\"'),
        )
        print(result)


if __name__ == "__main__":
    main()
