from llm_sdk import Small_LLM_Model

from ..parsing import FilesData, FunctionDefinition
from .generate_parameter import generate_parameter
from .generate_types import generate_enum


def generate_function_name(
    llm: Small_LLM_Model, prompt: str, text: str, files_data: FilesData
) -> str:
    initial_prompt = "allowed functions:\n```\n"
    for function_definition in files_data.functions_definition:
        initial_prompt += f"{function_definition}\n"
    initial_prompt += "```\n"
    function_names = [
        function_definition.name
        for function_definition in files_data.functions_definition
    ]
    function_name = generate_enum(llm, function_names, initial_prompt + text)
    return function_name


def generate_output(
    llm: Small_LLM_Model, prompt: str, files_data: FilesData
) -> str:
    text = f'{{"prompt":"{prompt}","name":'
    function_name = generate_function_name(llm, prompt, text, files_data)
    text += function_name
    text += ',"parameters":{'
    function: FunctionDefinition = list(
        filter(
            lambda function: function.name == function_name[1:-1],
            files_data.functions_definition,
        )
    )[0]
    for parameter_name in function.parameters.keys():
        text += f'"{parameter_name}"'
        text += ":"
        text += generate_parameter(
            llm,
            function,
            text,
            prompt,
            parameter_name,
        )
    text += "}"
    return text
