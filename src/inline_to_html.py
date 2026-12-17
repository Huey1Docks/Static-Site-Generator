text = "Hello_world `code` *important*"
from enum import Enum 
from src/textnode import TextNode 
class TextNode(Enum):
    BOLD =  "**"
    ITALIC =  "_"
    CODE= "`"

delimiter = ["**", "`", "_"]

text_list = []
for n in delimiter:
    text_list.append(text.split(n))


def inline_text():
    n = text.replace(" ", "")
    text_nodes = []
    for letter in n:
        if letter in delimiter:
            nodes = text.split(letter)
            for i in range(len(nodes)):
                if i%2 != 0:
                    text_nodes.append(TextNode(nodes[i], text_type(letter)))

    return text_nodes 

def text_type(var):
    key = TextType(var).name
    return TextType.key 
