import json
import os
import sys

from pydantic import ValidationError

from call_me_maybe import Arguments, FilesData, generate_output
from llm_sdk.llm_sdk import Small_LLM_Model


def get_arguments() -> Arguments:
    """
    parses the arguments and handles exceptions
    if no error, returns an Arguments instance
    otherwise print an error message and exit with 1
    """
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
    """
    reads and parses the input files while handling errors
    if no error, returns a FilesData instance
    otherwise print an error message and exit with 1
    """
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


def output_solution(filename: str, output: str) -> None:
    """
    export the solution in the output file
    while handling errors
    writes in the file
    if it fails, print an error message and exit with 1
    """
    try:
        dir_path = os.path.dirname(os.path.abspath(filename))
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        with open(filename, "w", encoding="utf8") as f:
            f.write(output)
    except OSError as e:
        print(f"failed to write output to file: {e}", file=sys.stderr)
        print(f"output: {output}", file=sys.stderr)


def main() -> None:
    """
    entry point of the program
    initialise the llm
    reads the arguments
    reads and parse the input files
    generates the output
    and writes it to the output file
    errors are handled at a lower level
    """
    llm = Small_LLM_Model()
    arguments = get_arguments()
    files_data = get_files_data(arguments)
    outputs = []

    for prompt in files_data.prompts:
        outputs.append(
            generate_output(llm, prompt.prompt.replace('"', '\\"'), files_data)
        )
    output_solution(arguments.output, "[\n" + ",\n".join(outputs) + "\n]")


if __name__ == "__main__":
    main()
