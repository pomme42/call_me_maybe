from typing import Any

from llm_sdk import Small_LLM_Model

from call_me_maybe.generation.generate_function_name import generate_name
from call_me_maybe.parsing import FunctionDefinition, parse_file

pattern = """
{
"prompt": "What is the sum of 2 and 3?",
"name": "%(name)",
"parameters": {"a": 2.0, "b": 3.0}
},
"""


def dumb_generation(
    llm: Small_LLM_Model, string: str, nb_tokens: int = 10
) -> Any:
    tokens = list(llm.encode(string).numpy()[0])
    for _ in range(nb_tokens):
        logits = llm.get_logits_from_input_ids(tokens)
        token = max(enumerate(logits), key=lambda logits: logits[1])[0]
        tokens.append(token)
    return "".join([llm.decode(token) for token in tokens])


def main() -> None:
    # prompts = parse_file("data/input/function_calling_tests.json", Prompt)
    function_definitions = parse_file(
        "data/input/functions_definition.json", FunctionDefinition
    )
    function_names = [
        function_definition.name
        for function_definition in function_definitions
    ]
    llm = Small_LLM_Model()
    prompt = (
        f"allowed functions:\n```{function_definitions}\n```\n"
        + "entre the function name to reverse the string 'worm':\n"
    )
    tokens = list(llm.encode(prompt).numpy()[0])
    print(generate_name(llm, function_names, tokens))


if __name__ == "__main__":
    main()
