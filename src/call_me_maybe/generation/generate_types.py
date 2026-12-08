from llm_sdk import Small_LLM_Model

from ..trie import Trie, get_int_trie


def generate_enum(
    llm: Small_LLM_Model, function_names: list[str], prompt: str
) -> str:
    previous_tokens = [token.item() for token in llm.encode(prompt)[0]]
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


def generate_bool(llm: Small_LLM_Model, prompt: str) -> str:
    previous_tokens = [token.item() for token in llm.encode(prompt)[0]]
    new_tokens = []
    trie = Trie(children={}, is_final=False)

    trie.add_strings(["true", "false"])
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
    previous_tokens = [token.item() for token in llm.encode(prompt)[0]]
    new_tokens = []
    trie = get_int_trie(end_character=end_character)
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


def generate_string(
    llm: Small_LLM_Model, prompt: str, end_character: str
) -> str:
    new_tokens = []
    prompt += '"'
    previous_tokens = [token.item() for token in llm.encode(prompt)[0]]
    for _ in range(30):
        logits = llm.get_logits_from_input_ids(previous_tokens)
        for key, value in enumerate(logits):
            str_token = llm.decode(key)
            if '"' in str_token[1:-1]:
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
        str_token = llm.decode(token)
        if str_token.startswith('"'):
            break
        previous_tokens.append(token)
        new_tokens.append(token)
        if str_token.endswith('"'):
            break
    result = '"' + "".join([llm.decode(token) for token in new_tokens])
    if not result.endswith('"'):
        result += '"'
    return result + end_character
