from pydantic import BaseModel, ConfigDict, ValidationError


class Arguments(BaseModel):
    """
    Arguments Model
    holds the different parameters the cli supports
    - functions_definition being the path of the json file
    where we'll find the definitions of the functions
    - input being the path of the json file
    where we'll find the prompts
    - output being the path of the json file
    to which we'll write the output
    """

    model_config = ConfigDict(extra="forbid")

    functions_definition: str = "data/input/functions_definition.json"
    input: str = "data/input/function_calling_tests.json"
    output: str = "data/output/function_calls.json"

    @staticmethod
    def get_from_argv(argv: list[str]) -> "Arguments":
        """
        takes a list of arguments expected but not required to be sys.argv[1:]
        and returns a instance of the class Arguments

        raises ValueError if the arguments given are in a wrong format
        (e.g. flag without value following it or unknown parameter)
        raise ValidationError if either the flags or their value are not valid
        """
        args = {}

        for i, flag in enumerate(argv):
            if i % 2 == 1:
                continue
            if not flag.startswith("--"):
                raise ValueError(f"unrecognized '{flag}' parameter")
            if i == len(argv) - 1:
                raise ValueError(f"missing value for '{flag}'")
            args[flag[2:]] = argv[i + 1]
        return Arguments.model_validate(args)


if __name__ == "__main__":
    import sys

    try:
        result = Arguments.get_from_argv(sys.argv[1:])
        print(result)
    except ValidationError as e:
        for error in e.errors():
            print(error)
    except ValueError as e:
        print(e)
