from llm_sdk import Small_LLM_Model

from ..parsing import FilesData, FunctionDefinition, get_valid_json_string
from .generate_parameter import generate_parameter
from .generate_types import generate_enum


def generate_function_name(
    llm: Small_LLM_Model, text: str, files_data: FilesData
) -> str:
    """
    takes the llm model, the text already written and the files_data
    then uses the llm to generate a valid function name
    using constrained decoding to ensure it is one that exists
    returns the expected function name inside of double quotes as a string
    """
    initial_prompt = "allowed functions:\n```\n"
    for function_definition in files_data.functions_definition:
        initial_prompt += f"{function_definition}\n"
    initial_prompt += "```\n"
    function_names = [
        get_valid_json_string(function_definition.name)
        for function_definition in files_data.functions_definition
    ]
    function_name = generate_enum(llm, function_names, initial_prompt + text)
    return function_name


def generate_output(
    llm: Small_LLM_Model, prompt: str, files_data: FilesData
) -> str:
    """
    takes the llm model, the prompt for which we need to generate the json
    the files_data
    then uses the llm to generate a valid output based on the prompt
    returns the result as a string valid for json parsing
    """
    text = f'{{"prompt":"{get_valid_json_string(prompt)}","name":'
    function_name = generate_function_name(llm, text, files_data)
    text += function_name
    text += ',"parameters":{'
    function: FunctionDefinition = list(
        filter(
            lambda function: get_valid_json_string(function.name)
            == function_name[1:-1],
            files_data.functions_definition,
        )
    )[0]
    for parameter_name in function.parameters.keys():
        text += f'"{get_valid_json_string(parameter_name)}"'
        text += ":"
        text += generate_parameter(
            llm,
            function,
            text,
            parameter_name,
        )
    text += "}"
    return text
