from textnode import TextType, TextNode
import re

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


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []

    pattern = r"\[(.*?)\]\((.*?)\)"

    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue

        matches = list(re.finditer(pattern, node.text))

        if not matches:
            new_nodes.append(node)
            continue

        previous_end = 0

        for match in matches:
            start, end = match.span()

            # Text before the link
            if start > previous_end:
                new_nodes.append(TextNode(node.text[previous_end:start], TextType.TEXT))

            # Link text and URL
            link_text = match.group(1)
            url = match.group(2)

            new_nodes.append(TextNode(link_text, TextType.LINK, url))

            previous_end = end

        # Remaining text after the last link
        if previous_end < len(node.text):
            new_nodes.append(TextNode(node.text[previous_end:], TextType.TEXT))

    return new_nodes


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []

    pattern = r"!\[(.*?)\]\((.*?)\)"

    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue

        matches = list(re.finditer(pattern, node.text))

        if not matches:
            new_nodes.append(node)
            continue

        previous_end = 0

        for match in matches:
            start, end = match.span()

            # Text before the image
            if start > previous_end:
                new_nodes.append(TextNode(node.text[previous_end:start], TextType.TEXT))

            # Image alt text and URL
            alt_text = match.group(1)
            url = match.group(2)

            new_nodes.append(TextNode(alt_text, TextType.IMAGE, url))

            previous_end = end

        # Remaining text
        if previous_end < len(node.text):
            new_nodes.append(TextNode(node.text[previous_end:], TextType.TEXT))

    return new_nodes


def extract_markdown_images(text):
    match = re.findall(r"!\[(.*?(?:\s+\w+)*)\]\((.*?)\)", text)
    return match


def extract_markdown_links(text):
    match = re.findall(r"\[(.*?(?:\s+\w+)*)\]\((.*?)\)", text)
    return match


def text_to_textnodes(text: str) -> list[TextNode]:
    nodes = [TextNode(text, TextType.TEXT)]

    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)

    return nodes
    
def markdown_to_blocks(markdown: str)-> list[str]:
    blocks = []
    blocks.extend(line.strip() for line in markdown.split('\n\n') if line.strip())
    return blocks
