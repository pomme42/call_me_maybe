from llm_sdk import Small_LLM_Model

from ..trie import Trie, get_float_trie, get_int_trie


def generate_enum(llm: Small_LLM_Model, strings: list[str], text: str) -> str:
    """
    takes the llm model, a list of string and the text previously written
    merge the strings in one single trie
    then uses the llm to generate a valid string by following the trie
    which guarantees the generated string to be one of the input strings
    and returns it
    """
    previous_tokens = [token.item() for token in llm.encode(text)[0]]
    new_tokens = []
    trie = Trie(children={}, is_final=False)

    trie.add_strings(map(lambda name: '"' + name + '"', strings))
    while trie.is_there_multiple_paths():
        logits = llm.get_logits_from_input_ids(previous_tokens)
        for key, value in enumerate(logits):
            str_token = llm.decode([key])
            if not trie.is_string_valid(str_token):
                logits[key] = float("-inf")
        token = max(enumerate(logits), key=lambda logit: logit[1])[0]
        previous_tokens.append(token)
        new_tokens.append(token)
        trie = trie.progress(llm.decode([token]))
    return (
        "".join([llm.decode([token]) for token in new_tokens])
        + trie.get_first_path()
    )


def generate_bool(llm: Small_LLM_Model, text: str) -> str:
    """
    takes the llm model and the text previously written
    merge true and false into a single trie
    then uses the llm to generate either one of those by following the trie
    and returns the result as a string
    """
    previous_tokens = [token.item() for token in llm.encode(text)[0]]
    new_tokens = []
    trie = Trie(children={}, is_final=False)

    trie.add_strings(["true", "false"])
    while trie.is_there_multiple_paths():
        logits = llm.get_logits_from_input_ids(previous_tokens)
        for key, value in enumerate(logits):
            str_token = llm.decode([key])
            if not trie.is_string_valid(str_token):
                logits[key] = float("-inf")
        token = max(enumerate(logits), key=lambda logits: logits[1])[0]
        previous_tokens.append(token)
        new_tokens.append(token)
        trie = trie.progress(llm.decode([token]))
    return (
        "".join([llm.decode([token]) for token in new_tokens])
        + trie.get_first_path()
    )


def generate_int(
    llm: Small_LLM_Model, text: str, is_float: bool, end_character: str = "\n"
) -> str:
    """
    takes the llm model, the text previously written and the
    expectd end character
    generate a finite state machine using a trie
    uses that finite state machine to ensure the correct generation
    of a float formated number by the llm
    returns the result as a string
    """
    previous_tokens = [token.item() for token in llm.encode(text)[0]]
    new_tokens: list[int] = []
    if is_float:
        trie = get_float_trie(end_character=end_character)
    else:
        trie = get_int_trie(end_character=end_character)
    while not trie.is_final:
        logits = llm.get_logits_from_input_ids(previous_tokens)
        for key, value in enumerate(logits):
            str_token = llm.decode([key])
            if (
                str_token.startswith(end_character)
                and end_character in trie.children
            ):
                continue
            if not trie.is_string_valid(str_token):
                logits[key] = float("-inf")
        token = max(enumerate(logits), key=lambda logits: logits[1])[0]
        if llm.decode([token]).startswith(end_character):
            return (
                "".join([llm.decode([token]) for token in new_tokens])
                + end_character
            )
        previous_tokens.append(token)
        new_tokens.append(token)
        trie = trie.progress(llm.decode([token]))
    return "".join([llm.decode([token]) for token in new_tokens])


def generate_string(
    llm: Small_LLM_Model, text: str, end_character: str
) -> str:
    """
    takes the llm model, the text previously written and the
    expectd end character
    generates a valid json string using constrained decoding
    to ensure that the generated string will be a valid json string
    """
    new_tokens = []
    text += '"'
    previous_tokens = [token.item() for token in llm.encode(text)[0]]
    for _ in range(30):
        logits = llm.get_logits_from_input_ids(previous_tokens)
        for key, value in enumerate(logits):
            str_token = llm.decode([key])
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
        str_token = llm.decode([token])
        if str_token.startswith('"'):
            break
        previous_tokens.append(token)
        new_tokens.append(token)
        if str_token.endswith('"'):
            break
    result = '"' + "".join([llm.decode([token]) for token in new_tokens])
    if not result.endswith('"'):
        result += '"'
    return result + end_character
