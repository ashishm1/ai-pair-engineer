from pathlib import Path

from tree_sitter import Language, Parser
import tree_sitter_typescript


TS_LANGUAGE = Language(tree_sitter_typescript.language_typescript())

parser = Parser(TS_LANGUAGE)


def get_node_text(node, source):
    return source[node.start_byte : node.end_byte]


SYMBOL_TYPES = {
    "function_declaration",
    "class_declaration",
    "method_definition",
}


def extract_symbols(file_path):

    source = Path(file_path).read_text()

    tree = parser.parse(bytes(source, "utf8"))

    symbols = []

    stack = [tree.root_node]

    while stack:
        node = stack.pop()

        if node.type in SYMBOL_TYPES:
            name_node = node.child_by_field_name("name")

            if not name_node:
                continue

            symbols.append(
                {
                    "name": get_node_text(
                        name_node,
                        source,
                    ),
                    "type": node.type,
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
