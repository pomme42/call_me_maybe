from llm_sdk import Small_LLM_Model

from ..parsing import get_file_content, parse_file
from ..parsing.function_definition import FunctionDefinition
from .generate_types import generate_enum, generate_int, generate_string


def generate_dict(llm: Small_LLM_Model, prompt: str) -> str:
    function_definitions = parse_file(
        "data/input/functions_definition.json", FunctionDefinition
    )
    initial_prompt = f"""allowed functions:
```
{get_file_content("data/input/functions_definition.json")}
```
"""
    text = f'{{"prompt":"{prompt}","name":'
    function_names = [
        function_definition.name
        for function_definition in function_definitions
    ]
    function_name = generate_enum(llm, function_names, initial_prompt + text)
    text += function_name
    text += ',"parameters":{'
    function: FunctionDefinition = list(
        filter(
            lambda function: function.name == function_name[1:-1],
            function_definitions,
        )
    )[0]
    parameters = function.parameters
    while parameters:
        parameter_name = generate_enum(
            llm, list(parameters.keys()), initial_prompt + text
        )
        text += parameter_name
        text += ":"
        if len(parameters) > 1:
            end_character = ","
        else:
            end_character = "}"
        if function.parameters[parameter_name[1:-1]].type == "string":
            text += generate_string(llm, initial_prompt + text, end_character)
        else:
            text += generate_int(
                llm, initial_prompt + text, end_character=end_character
            )
        del parameters[parameter_name[1:-1]]
    text += "}"
    return text
