from llm_sdk import Small_LLM_Model

from ..parsing.function_definition import FunctionDefinition
from .generate_types import generate_bool, generate_int, generate_string


def generate_parameter(
    llm: Small_LLM_Model,
    function: FunctionDefinition,
    text: str,
    prompt: str,
    parameter: str,
) -> str:
    initial_prompt = f"""
number should be output in a float format, if a number was supposed to be an
int, just put a single .0 at the end (e.g. 3.0 for 3)
never use single quote unless explicitely needed
keep it as short as possible
function definition:
{function}
output:
"""
    end_character = "}"
    if parameter != list(function.parameters.keys())[-1]:
        end_character = ","

    if function.parameters[parameter].type == "string":
        result = generate_string(llm, initial_prompt + text, end_character)
    elif function.parameters[parameter].type == "number":
        result = generate_int(
            llm, initial_prompt + text, end_character=end_character
        )
    elif function.parameters[parameter].type == "boolean":
        result = generate_bool(llm, initial_prompt + text) + end_character
    return result
