import unittest
from htmlnode import HTMLNode, LeafNode, ParentNode


class HtmlNode(unittest.TestCase):
    def setUp(self):
        self.node = HTMLNode(
            "a",
            "This is a test case",
            None,
            {
                "href": "https://www.google.com",
                "target": "_blank",
            },
        )

    def test_props_to_html(self):
        self.assertEqual(
            self.node.props_to_html(), ' href="https://www.google.com" target="_blank"'
        )
        node = HTMLNode(
            "p",
            "This is a test case",
            None,
            {
                "href": "https://www.google.com",
                "target": "__blank",
            },
        )
        self.assertNotEqual(node.props_to_html(), None)


class LeafNodeTest(unittest.TestCase):
    def setUp(self):
        self.node = LeafNode("p", "Hello, world!")

    def test_leaf_to_html_p(self):
        self.assertEqual(self.node.to_html(), "<p>Hello, world!</p>")


class ParentNodeTest(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )


if __name__ == "__main__":
    unittest.main()
