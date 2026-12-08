from ..llm_sdk import Small_LLM_Model
from ..parsing.function_definition import FunctionDefinition, Type
from .generate_types import generate_enum


def generate_parameter_name(
    llm: Small_LLM_Model, function: FunctionDefinition, text: str, prompt: str
) -> str:
    parameters = function.parameters
    initial_prompt = f"""prompt: {prompt}
function:
```
{function}
```
"""
    return generate_enum(llm, list(parameters.keys()), initial_prompt + text)


def generate_parameter(
    llm: Small_LLM_Model,
    function: FunctionDefinition,
    text: str,
    prompt: str,
    parameter: str,
    parameters: dict[str, Type],
) -> str:
    end_character = "}"
    if len(parameters) > 1:
        end_character = ","

    if function.parameters[parameter].type == "string":
        text += generate_string(llm, initial_prompt + text, end_character)
    else:
        text += generate_int(
            llm, initial_prompt + text, end_character=end_character
        )
    del parameters[parameter]
    return ""


def generate_parameters(
    llm: Small_LLM_Model, prompt: str, function: FunctionDefinition
) -> str:
    text = ""
    parameters = function.parameters.copy()
    while parameters:
        parameter_name = generate_parameter_name(llm, function, text, prompt)
        text += parameter_name
        text += ":"
        text += generate_parameter(
            llm, function, text, prompt, parameter_name[1:-1], parameters
        )
    text += "}"
    return text
