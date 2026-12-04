from llm_sdk import Small_LLM_Model

from ..trie.trie import Trie


def generate_name(
    llm: Small_LLM_Model, function_names: list[str], previous_tokens: list[int]
) -> str:
    new_tokens = []
    trie = Trie(children={}, value="", is_final=False)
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
