from .trie import Trie


def get_float_trie(end_character: str = "\n", max_depth: int = 12) -> "Trie":
    """
    generates a finite state machine using the trie structure
    should be equivalent to the following regex
    /-?\\d{1,12}.\\d{1,12}/
    meaning it takes:
    - an optional minus sign
    - 1 to 12 digits
    - a .
    - 1 to 12 digits
    the max number of digits can be modified using the max_depth parameter
    and it puts as final node the end character (default='\n')
    """
    root = Trie(children={}, is_final=False)
    sign_node = Trie(children={}, is_final=False)
    point_node = Trie(children={}, is_final=False)
    first_digit_node = Trie(children={}, is_final=False)
    second_digit_node = Trie(children={}, is_final=False)
    final_node = Trie(children={}, is_final=True)

    root.children["-"] = sign_node

    current_node = first_digit_node
    for letter in "0123456789":
        root.children[letter] = first_digit_node
        sign_node.children[letter] = first_digit_node
    current_node.children["."] = point_node

    for i in range(max_depth):
        new_node = Trie(children={}, is_final=False)
        for letter in "0123456789":
            current_node.children[letter] = new_node
        current_node = new_node
        current_node.children["."] = point_node

    current_node = second_digit_node
    for letter in "0123456789":
        point_node.children[letter] = current_node
    current_node.children[end_character] = final_node

    for i in range(max_depth):
        new_node = Trie(children={}, is_final=False)
        for letter in "0123456789":
            current_node.children[letter] = new_node
        current_node = new_node
        current_node.children[end_character] = final_node
    return root


def get_int_trie(end_character: str = "\n", max_depth: int = 12) -> "Trie":
    """
    generates a finite state machine using the trie structure
    should be equivalent to the following regex
    /-?\\d{1,12}/
    meaning it takes:
    - an optional minus sign
    - 1 to 12 digits
    - a .
    - 1 to 12 digits
    the max number of digits can be modified using the max_depth parameter
    and it puts as final node the end character (default='\n')
    """
    root = Trie(children={}, is_final=False)
    sign_node = Trie(children={}, is_final=False)
    first_digit_node = Trie(children={}, is_final=False)
    final_node = Trie(children={}, is_final=True)

    root.children["-"] = sign_node

    current_node = first_digit_node
    for letter in "0123456789":
        root.children[letter] = first_digit_node
        sign_node.children[letter] = first_digit_node
    current_node.children[end_character] = final_node

    for i in range(max_depth):
        new_node = Trie(children={}, is_final=False)
        for letter in "0123456789":
            current_node.children[letter] = new_node
        current_node = new_node
        current_node.children[end_character] = final_node

    return root
