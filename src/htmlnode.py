class HTMLNode:
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError

    def props_to_html(self):
        if self.props is None:
            return ""
        string = ""
        for key, value in self.props.items():
            string += f' {key}="{value}"'

        return string

    def __repr__(self):
        return f"tag={self.tag}, value={self.value}, children={self.children}, props={self.props}"


class LeafNode(HTMLNode):
    def __init__(self, tag=None, value=None, props=None):
        super(LeafNode, self).__init__(tag, value, children=None, props=props)

    def to_html(self):
        if not self.value:
            raise ValueError

        if not self.tag:
            return f"{self.value}"

        return f"<{self.tag}{self.props_to_html() if self.props else ''}>{self.value}</{self.tag}>"

    def __repr__(self):
        return f"LeafNode({self.tag},{self.value},{self.props})"


class ParentNode(HTMLNode):
    def __init__(self, tag, children, props=None):
        super().__init__(tag, None, children, props)

    def to_html(self):
        if not self.tag:
            raise ValueError("ParentNode must have a tag")

        if not self.children:
            raise ValueError("ParenNode is missing Children")

        children_html = ""
        for child in self.children:
            text = child.to_html()
            children_html += text

        return f"<{self.tag}{self.props if self.props else ''}>{children_html}</{self.tag}>"
