from textnode import TextType, TextNode


def main():
    dummy = TextNode(
        "This is some anchor text", TextType["LINK"], "https://www.boot.dev"
    )
    return dummy.__repr__


print(main())
a = TextNode("hi", TextType.LINK, "https://x.com")
b = TextNode("hi", TextType.LINK, "https://x.com")
print(a == b)  # should print True
