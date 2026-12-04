from typing import Iterable

from pydantic import BaseModel, Field


class Trie(BaseModel):
    children: dict[str, "Trie"]
    value: str = Field(max_length=1)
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
            child = Trie(children={}, value=letter, is_final=False)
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
