import unittest
from textnode import TextNode, TextType, text_node_to_html
from inline_to_html import split_nodes_delimiter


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


if __name__ == "__main__":
    unittest.main()
