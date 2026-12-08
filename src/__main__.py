from typing import Any

from llm_sdk import Small_LLM_Model

from call_me_maybe.generation.generate_function_name import generate_dict
from call_me_maybe.parsing import Prompt, parse_file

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
    llm = Small_LLM_Model()
    prompts = parse_file("data/input/function_calling_tests.json", Prompt)
    for prompt in prompts[::-1]:
        result = generate_dict(
            llm,
            prompt.prompt.replace('"', '\\"'),
        )
        print(result)


if __name__ == "__main__":
    main()
