import unittest
from textnode import TextNode, TextType, text_node_to_html
from inline_to_html import (
    split_nodes_delimiter,
    markdown_to_blocks,
    extract_markdown_images,
    extract_markdown_links,
    text_to_textnodes,
    split_nodes_link,
    split_nodes_image,
)


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)
        node3 = TextNode("This is a text node", TextType.TEXT)
        node4 = TextNode("This is a text node", TextType.BOLD)
        self.assertNotEqual(node3, node4)
        node5 = TextNode("", TextType.IMAGE)
        node6 = TextNode("This is a text node", TextType.IMAGE)
        self.assertNotEqual(node5, node6)
        node7 = TextNode(1234, TextType.BOLD)
        node8 = TextNode(1234, TextType.BOLD)
        self.assertEqual(node7, node8)

    def test_url_property(self):
        node = TextNode("This is a test node", TextType.TEXT, None)
        self.assertIsNone(node.url)
        node1 = TextNode("This is a test node", TextType.TEXT)
        self.assertEqual(node, node1)

    def test_not_eq_different_url(self):
        node = TextNode("hi", TextType.LINK, "https://a.com")
        node2 = TextNode("hi", TextType.LINK, "https://b.com")
        self.assertNotEqual(node, node2)

    def test_not_eq_url_vs_none(self):
        node = TextNode("hi", TextType.LINK, "https://a.com")
        node2 = TextNode("hi", TextType.LINK)
        self.assertNotEqual(node, node2)

    def test_text_node_to_html(self):
        leaf_node = text_node_to_html(
            TextNode("This is a test leaf node", TextType.TEXT)
        )
        self.assertEqual(
            leaf_node.__repr__(),
            "LeafNode(None,This is a test leaf node,None)",
        )

        self.assertEqual(leaf_node.to_html(), "This is a test leaf node")

        bold_node = TextNode("This is a test leaf node", TextType.BOLD)
        self.assertEqual(
            text_node_to_html(bold_node).__repr__(),
            "LeafNode(b,This is a test leaf node,None)",
        )

        node = TextNode("hello", TextType.BOLD)
        self.assertEqual(text_node_to_html(node).to_html(), "<b>hello</b>")

        node = TextNode("click", TextType.LINK, "https://boot.dev")
        self.assertEqual(
            text_node_to_html(node).to_html(),
            '<a href="https://boot.dev" alt="click">click</a>',
        )

    def test_split_code(self):
        nodes = [TextNode("This is a `code block` text", TextType.TEXT)]
        self.assertEqual(
            split_nodes_delimiter(nodes, "`", TextType.CODE),
            [
                TextNode("This is a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" text", TextType.TEXT),
            ],
        )

    def test_split_bold(self):
        nodes = [TextNode("Some **bold** words", TextType.TEXT)]
        self.assertEqual(
            split_nodes_delimiter(nodes, "**", TextType.BOLD),
            [
                TextNode("Some ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" words", TextType.TEXT),
            ],
        )

    def test_split_multiple_sections(self):
        nodes = [TextNode("a `b` c `d` e", TextType.TEXT)]
        self.assertEqual(
            split_nodes_delimiter(nodes, "`", TextType.CODE),
            [
                TextNode("a ", TextType.TEXT),
                TextNode("b", TextType.CODE),
                TextNode(" c ", TextType.TEXT),
                TextNode("d", TextType.CODE),
                TextNode(" e", TextType.TEXT),
            ],
        )

    def test_split_no_delimiter(self):
        nodes = [TextNode("plain text", TextType.TEXT)]
        self.assertEqual(
            split_nodes_delimiter(nodes, "`", TextType.CODE),
            [TextNode("plain text", TextType.TEXT)],
        )

    def test_split_skips_non_text_nodes(self):
        nodes = [TextNode("`not split`", TextType.BOLD)]
        self.assertEqual(
            split_nodes_delimiter(nodes, "`", TextType.CODE),
            [TextNode("`not split`", TextType.BOLD)],
        )

    def test_split_unmatched_delimiter(self):
        nodes = [TextNode("broken `code here", TextType.TEXT)]
        with self.assertRaises(Exception):
            split_nodes_delimiter(nodes, "`", TextType.CODE)

    def test_two_paragraphs(self):
        self.assertEqual(markdown_to_blocks("a\n\nb"), ["a", "b"])

    def test_extra_blank_lines(self):
        self.assertEqual(markdown_to_blocks("a\n\n\n\nb"), ["a", "b"])

    def test_three_newlines_leaves_no_stray_newlines(self):
        self.assertEqual(markdown_to_blocks("a\n\n\nb"), ["a", "b"])

    def test_whitespaces_only_block_dropped(self):
        self.assertEqual(markdown_to_blocks("a\n\n \n\nb"), ["a", "b"])

    def test_leading_and_trailing_blank_lines_dropped(self):
        self.assertEqual(markdown_to_blocks(" a\n\n\nb "), ["a", "b"])

    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_single_image(self):
        text = "![cat](https://example.com/cat.png)"

        expected = [("cat", "https://example.com/cat.png")]

        self.assertEqual(extract_markdown_images(text), expected)

    def test_multiple_images(self):
        text = "![cat](https://example.com/cat.png) ![dog](https://example.com/dog.png)"

        expected = [
            ("cat", "https://example.com/cat.png"),
            ("dog", "https://example.com/dog.png"),
        ]

        self.assertEqual(extract_markdown_images(text), expected)

    def test_image_with_spaces(self):
        text = "![cute little cat](https://example.com/cat.png)"

        expected = [("cute little cat", "https://example.com/cat.png")]

        self.assertEqual(extract_markdown_images(text), expected)

    def test_no_images(self):
        text = "This text contains no images."

        self.assertEqual(extract_markdown_images(text), [])

    def test_single_link(self):
        text = "[Google](https://google.com)"

        expected = [("Google", "https://google.com")]

        self.assertEqual(extract_markdown_links(text), expected)

    def test_multiple_links(self):
        text = "[Google](https://google.com) [GitHub](https://github.com)"

        expected = [("Google", "https://google.com"), ("GitHub", "https://github.com")]

        self.assertEqual(extract_markdown_links(text), expected)

    def test_link_with_spaces(self):
        text = "[Visit Google](https://google.com)"

        expected = [("Visit Google", "https://google.com")]

        self.assertEqual(extract_markdown_links(text), expected)

    def test_no_links(self):
        text = "This text contains no links."

        self.assertEqual(extract_markdown_links(text), [])

        def test_multiple_links(self):
            node = TextNode(
                "A [Google](google.com) B [GitHub](github.com) C", TextType.TEXT
            )

            result = split_nodes_link([node])

            expected = [
                TextNode("A ", TextType.TEXT),
                TextNode("Google", TextType.LINK, "google.com"),
                TextNode(" B ", TextType.TEXT),
                TextNode("GitHub", TextType.LINK, "github.com"),
                TextNode(" C", TextType.TEXT),
            ]

            self.assertEqual(result, expected)


def test_text_to_textnodes(self):
    text = (
        "This is **text** with an _italic_ word and a "
        "`code block` and an ![obi wan image]"
        "(https://i.imgur.com/fJRm4Vk.jpeg) and a "
        "[link](https://boot.dev)"
    )

    expected = [
        TextNode("This is ", TextType.TEXT),
        TextNode("text", TextType.BOLD),
        TextNode(" with an ", TextType.TEXT),
        TextNode("italic", TextType.ITALIC),
        TextNode(" word and a ", TextType.TEXT),
        TextNode("code block", TextType.CODE),
        TextNode(" and an ", TextType.TEXT),
        TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
        TextNode(" and a ", TextType.TEXT),
        TextNode("link", TextType.LINK, "https://boot.dev"),
    ]

    self.assertEqual(text_to_textnodes(text), expected)

    def test_text_to_textnodes_plain_text(self):
        text = "Just ordinary text."

        expected = [TextNode("Just ordinary text.", TextType.TEXT)]

        self.assertEqual(text_to_textnodes(text), expected)

    def test_text_to_textnodes_multiple_formats(self):
        text = "**bold** and _italic_ and `code`"

        expected = [
            TextNode("bold", TextType.BOLD),
            TextNode(" and ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" and ", TextType.TEXT),
            TextNode("code", TextType.CODE),
        ]

        self.assertEqual(text_to_textnodes(text), expected)

    def test_text_to_textnodes_multiple_links(self):
        text = "[Google](https://google.com) and [GitHub](https://github.com)"

        expected = [
            TextNode("Google", TextType.LINK, "https://google.com"),
            TextNode(" and ", TextType.TEXT),
            TextNode("GitHub", TextType.LINK, "https://github.com"),
        ]

        self.assertEqual(text_to_textnodes(text), expected)


if __name__ == "__main__":
    unittest.main()
