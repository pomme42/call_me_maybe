import json
import os
import sys

from llm_sdk import Small_LLM_Model
from pydantic import ValidationError

from call_me_maybe.arguments import Arguments
from call_me_maybe.generation.generate_output import generate_output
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


def output_solution(filename: str, output: str) -> None:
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
