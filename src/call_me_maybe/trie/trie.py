from typing import Iterable

from pydantic import BaseModel, Field


class Trie(BaseModel):
    children: dict[str, "Trie"]
    is_final: bool = Field(False)

    def add_strings(self, strings: Iterable[str]) -> None:
        for string in strings:
            self.add_string(string)

    def add_string(self, string: str) -> None:
        if not string:
            self.is_final = True
            return
        letter = string[0]
        if not self.children.get(letter):
            child = Trie(children={}, is_final=False)
            self.children[letter] = child
        self.children[letter].add_string(string[1:])

    def is_string_valid(self, string: str) -> bool:
        if not string:
            return True
        child = self.children.get(string[0])
        if not child:
            return False
        return child.is_string_valid(string[1:])

    def progress(self, string: str) -> "Trie":
        if not string:
            return self
        return self.children[string[0]].progress(string[1:])

    @staticmethod
    def get_int_trie(end_character: str = "\n", max_depth: int = 12) -> "Trie":
        root = Trie(children={}, is_final=False)
        sign_node = Trie(children={}, is_final=False)
        point_node = Trie(children={}, is_final=False)
        first_digit_node = Trie(children={}, is_final=False)
        second_digit_node = Trie(children={}, is_final=False)
        final_node = Trie(children={}, is_final=True)

        root.children["-"] = sign_node

        current_node = first_digit_node
        for letter in "123456789":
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
