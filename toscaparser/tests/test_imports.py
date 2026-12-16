import os

from toscaparser.tosca_template import ToscaTemplate


def _write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "tosca_definitions_version: tosca_simple_yaml_1_3\n" + body
    )


def test_a_nested_relative_imports_file_is_relative_to_the_root(tmp_path):
    """SourceInfo's file is relative to the root for an import relative to a
    file in a subdirectory; an absolute path is left as it is."""
    _write(
        tmp_path / "c.yaml",
        "node_types:\n  C:\n    derived_from: tosca.nodes.Root\n",
    )
    _write(
        tmp_path / "e.yaml",
        "node_types:\n  E:\n    derived_from: tosca.nodes.Root\n",
    )
    _write(
        tmp_path / "a" / "d.yaml",
        "node_types:\n  D:\n    derived_from: tosca.nodes.Root\n",
    )
    _write(
        tmp_path / "a" / "b.yaml",
        f"""imports:
  - file: ../c.yaml
  - file: d.yaml
  - file: {tmp_path / "e.yaml"}
node_types:
  B:
    derived_from: C
""",
    )
    _write(
        tmp_path / "main.yaml",
        """imports:
  - file: a/b.yaml
topology_template:
  node_templates:
    b:
      type: B
""",
    )
    tosca = ToscaTemplate(str(tmp_path / "main.yaml"))
    files = {
        os.path.relpath(ns.source_info["path"], tmp_path): ns.source_info[
            "file"
        ]
        for ns in tosca.topology_template.custom_defs.all_namespaces.values()
        if ns.source_info and ns.source_info["path"]
    }
    assert files == {
        "main.yaml": "",
        "a/b.yaml": "a/b.yaml",
        "c.yaml": "c.yaml",
        "a/d.yaml": "a/d.yaml",
        "e.yaml": str(tmp_path / "e.yaml"),
    }


def test_a_converted_modules_imports_are_relative_to_its_source():
    """A module converted to ``pkg/__pycache__/b.yaml`` resolves its imports
    against ``pkg``, the directory of its source ``b.py``."""
    from toscaparser.imports import ImportsLoader

    loader = ImportsLoader(None, None, file="pkg/__pycache__/b.yaml")
    assert loader._relative_to_root("c.yaml") == "pkg/c.yaml"
    assert loader._relative_to_root("__pycache__/c.yaml") == "pkg/__pycache__/c.yaml"
    at_root = ImportsLoader(None, None, file="__pycache__/b.yaml")
    assert at_root._relative_to_root("__pycache__/c.yaml") == "__pycache__/c.yaml"
