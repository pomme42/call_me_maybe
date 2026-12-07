from llm_sdk import Small_LLM_Model

from ..parsing import get_file_content, parse_file
from ..parsing.function_definition import FunctionDefinition
from ..trie.trie import Trie


def generate_enum(
    llm: Small_LLM_Model, function_names: list[str], prompt: str
) -> str:
    previous_tokens = list(llm.encode(prompt).numpy()[0])
    new_tokens = []
    trie = Trie(children={}, is_final=False)
    trie.add_strings(map(lambda name: '"' + name + '"', function_names))
    while not trie.is_final:
        logits = llm.get_logits_from_input_ids(previous_tokens)
        for key, value in enumerate(logits):
            token = llm.decode(key)
            if not trie.is_string_valid(token):
                logits[key] = float("-inf")
        token = max(enumerate(logits), key=lambda logits: logits[1])[0]
        previous_tokens.append(token)
        new_tokens.append(token)
        trie = trie.progress(llm.decode(token))
    return "".join([llm.decode(token) for token in new_tokens])


def generate_int(
    llm: Small_LLM_Model, prompt: str, end_character: str = "\n"
) -> str:
    previous_tokens = list(llm.encode(prompt).numpy()[0])
    new_tokens = []
    trie = Trie.get_int_trie(end_character=end_character)
    while not trie.is_final:
        logits = llm.get_logits_from_input_ids(previous_tokens)
        for key, value in enumerate(logits):
            token = llm.decode(key)
            if not trie.is_string_valid(token):
                logits[key] = float("-inf")
        token = max(enumerate(logits), key=lambda logits: logits[1])[0]
        previous_tokens.append(token)
        new_tokens.append(token)
        trie = trie.progress(llm.decode(token))
    return "".join([llm.decode(token) for token in new_tokens])


def generate_string(llm: Small_LLM_Model, prompt: str) -> str:
    new_tokens = []
    prompt += '"'
    previous_tokens = list(llm.encode(prompt).numpy()[0])
    for _ in range(30):
        logits = llm.get_logits_from_input_ids(previous_tokens)
        for key, value in enumerate(logits):
            str_token = llm.decode(key)
            if '"' in str_token[:-1]:
                logits[key] = float("-inf")
                continue
            filtered_token = str_token
            for pattern in [
                "\\\\",
                "\\\t",
                "\\\n",
                "\\\b",
                "\\\f",
                "\\\r",
                "\\\t",
            ]:
                filtered_token = filtered_token.replace(pattern, "")
                if pattern[1:] in filtered_token:
                    logits[key] = float("-inf")
                    break
        token = max(enumerate(logits), key=lambda logits: logits[1])[0]
        previous_tokens.append(token)
        new_tokens.append(token)
        if llm.decode(token).endswith('"'):
            break
    result = '"' + "".join([llm.decode(token) for token in new_tokens])
    if not result.endswith('"'):
        result += '"'
    return result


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
    function_definitions = parse_file(
        "data/input/functions_definition.json", FunctionDefinition
    )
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
            text += generate_string(llm, initial_prompt + text)
            text += end_character
        else:
            text += generate_int(
                llm, initial_prompt + text, end_character=end_character
            )
        del parameters[parameter_name[1:-1]]
    text += "}"
    return text
