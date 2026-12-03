from typing import Any

from llm_sdk import Small_LLM_Model

from call_me_maybe.parsing import FunctionDefinition, Prompt, parse_file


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
    prompts = parse_file("data/input/function_calling_tests.json", Prompt)
    function_definitions = parse_file(
        "data/input/functions_definition.json", FunctionDefinition
    )
    llm = Small_LLM_Model()
    print(dumb_generation(llm, "quelle nombre est la réponse à la vie"))


if __name__ == "__main__":
    main()
