from llm_sdk import Small_LLM_Model

from ..parsing import get_file_content, parse_file
from ..parsing.function_definition import FunctionDefinition
from .generate_parameter import generate_parameter, generate_parameter_name
from .generate_types import generate_enum


def generate_function_name(
    llm: Small_LLM_Model, prompt: str, text: str
) -> str:
    function_definitions = parse_file(
        "data/input/functions_definition.json", FunctionDefinition
    )
    initial_prompt = f"""allowed functions:
```
{get_file_content("data/input/functions_definition.json")}
```
"""
    function_names = [
        function_definition.name
        for function_definition in function_definitions
    ]
    function_name = generate_enum(llm, function_names, initial_prompt + text)
    return function_name


def generate_dict(llm: Small_LLM_Model, prompt: str) -> str:
    function_definitions = parse_file(
        "data/input/functions_definition.json", FunctionDefinition
    )
    text = f'{{"prompt":"{prompt}","name":'
    function_name = generate_function_name(llm, prompt, text)
    text += function_name
    text += ',"parameters":{'
    function: FunctionDefinition = list(
        filter(
            lambda function: function.name == function_name[1:-1],
            function_definitions,
        )
    )[0]
    parameters = function.parameters.copy()
    while parameters:
        parameter_name = generate_parameter_name(
            llm, function, parameters, text, prompt
        )
        text += parameter_name
        text += ":"
        text += generate_parameter(
            llm,
            function,
            text,
            prompt,
            parameter_name[1:-1],
            parameters,
        )
    text += "}"
    return text
