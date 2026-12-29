from textnode import TextType, TextNode
import os
import shutil
import re
from inline_to_html import markdown_to_html_node
import sys


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    for entry in os.listdir(dir_path_content):
        source = os.path.join(dir_path_content, entry)
        dest = os.path.join(dest_dir_path, entry)

        if os.path.isfile(source):
            if source.endswith(".md"):
                dest = dest.removesuffix(".md") + ".html"
                generate_page(source, template_path, dest, basepath)
        else:
            generate_pages_recursive(source, template_path, dest, basepath)


def main():

    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
    copy_static()

    # root path is root of project
    root_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    content_path = os.path.join(root_path, "content")
    template_path = os.path.join(root_path, "template.html")
    public_path = os.path.join(root_path, "docs")

    generate_pages_recursive(content_path, template_path, public_path, basepath)


def copy_static():
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    PATH = os.path.join(ROOT, "docs/")

    if os.path.exists(PATH):
        shutil.rmtree(PATH)  # removes folder also

    os.mkdir(PATH)  # recreates folder

    STATIC_PATH = os.path.join(ROOT, "static/")

    shutil.copytree(STATIC_PATH, PATH, dirs_exist_ok=True)
    print(os.listdir(STATIC_PATH))


def extract_title(markdown):
    m = re.search(r"^# (.+)", markdown, re.MULTILINE)
    if m:
        return m.group(1).strip()
    raise ValueError("No h1 header found")


def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    with open(from_path, "r") as f:
        md = f.read()

    with open(template_path, "r") as f:
        template = f.read()

    html_text = markdown_to_html_node(md).to_html()
    title = extract_title(md)
    template = template.replace("{{ Title }}", title)
    template = template.replace("{{ Content }}", html_text)

    template = template.replace('href="/', f'href="{basepath}')
    template = template.replace('src="/', f'src="{basepath}')

    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, "w") as f:
        f.write(template)


main()
