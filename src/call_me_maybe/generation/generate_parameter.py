from llm_sdk import Small_LLM_Model

from ..parsing.function_definition import FunctionDefinition
from .generate_types import generate_bool, generate_int, generate_string


def generate_parameter(
    llm: Small_LLM_Model,
    function: FunctionDefinition,
    text: str,
    parameter: str,
) -> str:
    """
    takes the llm model
    the function for which we want to generate the parameter
    the text currently generated
    and the name of the parameter for which we want to generate the value
    then generates using the llm the value while respecting the expected type
    either a string inside double quotes, a number in float format or a
    boolean (true, false)
    returns the value as a string
    """
    initial_prompt = f"""
number should be output in a float format (e.g. 3.0 for 3)
integer should be output in an int format (e.g. 3)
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
            llm,
            initial_prompt + text,
            is_float=True,
            end_character=end_character,
        )
    elif function.parameters[parameter].type == "integer":
        result = generate_int(
            llm,
            initial_prompt + text,
            is_float=False,
            end_character=end_character,
        )
    elif function.parameters[parameter].type == "boolean":
        result = generate_bool(llm, initial_prompt + text) + end_character
    return result
