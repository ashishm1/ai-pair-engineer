from pathlib import Path

from tree_sitter import Language, Parser
import tree_sitter_python


PY_LANGUAGE = Language(tree_sitter_python.language())

parser = Parser(PY_LANGUAGE)


def get_node_text(node, source):
    return source[node.start_byte : node.end_byte]


def extract_symbols(file_path):

    source = Path(file_path).read_text()

    tree = parser.parse(bytes(source, "utf8"))

    symbols = []

    stack = [tree.root_node]

    while stack:
        node = stack.pop()

        if node.type in (
            "function_definition",
            "class_definition",
        ):
            name_node = node.child_by_field_name("name")

            symbols.append(
                {
                    "name": get_node_text(
                        name_node,
                        source,
                    ),
                    "type": (
                        "function" if node.type == "function_definition" else "class"
                    ),
                    "start_line": (node.start_point[0] + 1),
                    "end_line": (node.end_point[0] + 1),
                    "source": get_node_text(
                        node,
                        source,
                    ),
                }
            )

        stack.extend(node.children)

    return symbols
