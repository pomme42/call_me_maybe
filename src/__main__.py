from llm_sdk import Small_LLM_Model

from call_me_maybe.generation.generate_function_name import generate_dict
from call_me_maybe.parsing import Prompt, parse_file


def main() -> None:
    llm = Small_LLM_Model()
    prompts = parse_file("data/input/function_calling_tests.json", Prompt)
    for prompt in prompts:
        result = generate_dict(
            llm,
            prompt.prompt.replace('"', '\\"'),
        )
        print(result)


if __name__ == "__main__":
    main()
