from toscaparser.artifacts import Artifact
from toscaparser.tests.base import TestCase

CUSTOM_DEF = {
    "ToolWithVersion": {
        "derived_from": "tosca.artifacts.Root",
        "properties": {"version": {"type": "string", "required": False, "default": "latest"}},
    },
}


class ArtifactBuiltinPropertyTest(TestCase):
    """A built-in field (``version``) that the artifact's type also declares as a property."""

    def _version(self, tpl):
        artifact = Artifact("tool", dict(type="ToolWithVersion", file="tool", **tpl), CUSTOM_DEF)
        return artifact.get_properties()["version"].value

    def test_builtin_field_sets_the_property(self):
        self.assertEqual(self._version(dict(version="1.13.1")), "1.13.1")

    def test_the_property_itself_wins(self):
        tpl = dict(version="1.13.1", properties=dict(version="2.0"))
        self.assertEqual(self._version(tpl), "2.0")

    def test_neither_keeps_the_type_default(self):
        self.assertEqual(self._version({}), "latest")

    def test_a_type_without_the_property_gets_none(self):
        artifact = Artifact("plain", dict(type="tosca.artifacts.Root", file="f", version="1.0"))
        self.assertNotIn("version", artifact.get_properties())
        self.assertEqual(artifact.version, "1.0")
