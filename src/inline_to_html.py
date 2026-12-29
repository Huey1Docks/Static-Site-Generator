from textnode import TextType, TextNode, text_node_to_html
from blocknode import block_to_block_type, BlockType
from htmlnode import ParentNode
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


# TO_DO: decide which to keep
# duplicate in block.py along with test in test_block.py
def markdown_to_blocks(markdown: str) -> list[str]:
    return [line.strip() for line in markdown.split("\n\n") if line.strip()]


def text_to_children(text):
    text_nodes = text_to_textnodes(text)
    return [text_node_to_html(node) for node in text_nodes]


def heading_to_html_node(block):
    level = 0
    for ch in block:
        if ch == "#":
            level += 1
        else:
            break
    if level == 0 or level > 6:
        raise ValueError(f"Invalid heading level: {level}")
    text = block[level + 1 :]
    return ParentNode(f"h{level}", text_to_children(text))


def code_to_html_node(block):
    if not (block.startswith("```") and block.endswith("```")):
        raise ValueError("Invalid code block")
    inner = block[4:-3]
    text_node = TextNode(inner, TextType.TEXT)
    code_leaf = text_node_to_html(text_node)
    return ParentNode("pre", [ParentNode("code", [code_leaf])])


def quote_to_html_node(block):
    lines = block.split("\n")
    cleaned = []
    for line in lines:
        if not line.startswith(">"):
            raise ValueError("Invalid quote block")
        cleaned.append(line.lstrip(">").lstrip(" "))
    text = " ".join(cleaned)
    return ParentNode("blockquote", text_to_children(text))


def unordered_list_to_html_node(block):
    items = []
    for line in block.split("\n"):
        text = line[2:]
        items.append(ParentNode("li", text_to_children(text)))
    return ParentNode("ul", items)


def ordered_list_to_html_node(block):
    items = []
    for i, line in enumerate(block.split("\n")):
        prefix_len = len(f"{i + 1}. ")
        text = line[prefix_len:]
        items.append(ParentNode("li", text_to_children(text)))
    return ParentNode("ol", items)


def paragraph_to_html_node(block):
    text = " ".join(block.split("\n"))
    return ParentNode("p", text_to_children(text))


def markdown_to_html_node(markdown: str):
    blocks = markdown_to_blocks(markdown)

    block_nodes = []
    for block in blocks:
        text = block.replace("\n", " ")
        block_type = block_to_block_type(block)

        if block_type == BlockType.HEADING:
            block_nodes.append(heading_to_html_node(block))
        elif block_type == BlockType.CODE:
            block_nodes.append(code_to_html_node(block))
        elif block_type == BlockType.QUOTE:
            block_nodes.append(quote_to_html_node(block))
        elif block_type == BlockType.UNORDERED_LIST:
            block_nodes.append(unordered_list_to_html_node(block))
        elif block_type == BlockType.ORDERED_LIST:
            block_nodes.append(ordered_list_to_html_node(block))
        else:
            block_nodes.append(paragraph_to_html_node(block))

    return ParentNode("div", block_nodes)

    return blocks_nodes
