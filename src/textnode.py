from enum import Enum
from htmlnode import LeafNode
import re


class TextType(Enum):
    pattern: str  # declaaration for typecheckers, not able to look beyond class level declaration
    TEXT = ("text", "")
    BOLD = ("bold", "**")
    ITALIC = ("italic", "_")
    CODE = ("code", "`")
    LINK = ("link", "[]()")
    IMAGE = ("image", "![]()")

    def __new__(cls, define: str, pattern: str):
        obj = object.__new__(cls)
        obj._value_ = define
        obj.pattern = pattern
        return obj

    @classmethod
    def _missing_(cls, value):
        for member in cls:
            if member.pattern == value:
                return member
        return None


class TextNode:
    def __init__(self, text, text_type, url=None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, other):
        if not isinstance(other, TextNode):
            return NotImplemented
        return (
            self.text == other.text
            and self.text_type == other.text_type
            and self.url == other.url
        )

    def __repr__(self):
        return f"TextNode('{self.text}',{self.text_type},{self.url})"


def text_node_to_html(text_node: TextNode) -> LeafNode:
    if not isinstance(text_node, TextNode):
        raise TypeError("text_node must be an instance of class TextNode")

    node = text_node.text_type
    match node:
        case TextType.TEXT:
            return LeafNode(None, text_node.text)
        case TextType.BOLD:
            return LeafNode("b", text_node.text)
        case TextType.ITALIC:
            return LeafNode("i", text_node.text)
        case TextType.CODE:
            return LeafNode("code", text_node.text)
        case TextType.LINK:
            return LeafNode(
                "a", text_node.text, {"href": text_node.url, "alt": text_node.text}
            )
        case TextType.IMAGE:
            return LeafNode(
                "img", text_node.text, {"img": text_node.url, "alt": text_node.text}
            )
        case _:
            raise ValueError(f"Unknown text type: {node}")


def regex(text):
    match = re.search(r"\w", text)

    if match:
        return match.group()
    else:
        return "No match found"
