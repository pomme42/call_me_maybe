def get_valid_json_string(s: str) -> str:
    patterns = [
        "\\\\",
        "\\\t",
        "\\\n",
        "\\\b",
        "\\\f",
        "\\\r",
        '\\"',
    ]
    for pattern in patterns:
        s = s.replace(pattern[1:], pattern)
    return s
