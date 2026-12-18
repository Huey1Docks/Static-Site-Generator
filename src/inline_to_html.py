from textnode import TextType, TextNode


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:
    if not isinstance(TextType(delimiter), TextType):
        raise ValueError(f"delimiter not part of class TypeText: {delimiter}")

    changed_nodes = []
    for node in old_nodes:
        texts = []
        if node.text_type != TextType.TEXT:
            changed_nodes.append(node)
            continue
        texts.extend(node.text.split(delimiter))
        for i, part in enumerate(texts):
            if len(texts) % 2 == 0:
                raise ValueError(
                    f"invalid markdown: unclosed delimiter {delimiter} in {node.text}"
                )
            if part == "":
                continue
            if i % 2 == 0:
                changed_nodes.append(TextNode(part, TextType.TEXT, node.url))
            else:
                part_text_type = TextType(delimiter)
                changed_nodes.append(TextNode(part, part_text_type, node.url))
    return changed_nodes
