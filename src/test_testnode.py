import unittest
from textnode import TextNode, TextType, text_node_to_html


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


if __name__ == "__main__":
    unittest.main()
