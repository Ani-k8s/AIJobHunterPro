"""Unit tests for Plugin Registry and Job Portal Plugins."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.plugins.base_plugin import BasePlugin, JobListing
from app.plugins.registry import PluginRegistry, PluginRegistryError


class TestPluginRegistry(unittest.TestCase):
    """Test suite for Plugin Registry system."""

    def test_registered_plugins_list(self):
        """Verify that all 7 default portal plugins are auto-registered."""
        plugins = PluginRegistry.list_plugins()
        expected = ["foundit", "greenhouse", "indeed", "lever", "linkedin", "naukri", "workday"]
        self.assertEqual(plugins, expected)

    def test_get_plugin_instance(self):
        """Test retrieving registered plugins by name."""
        linkedin = PluginRegistry.get("linkedin")
        self.assertEqual(linkedin.portal_name, "linkedin")

        greenhouse = PluginRegistry.get("GreenHouse")
        self.assertEqual(greenhouse.portal_name, "greenhouse")

    def test_get_unregistered_plugin_raises_error(self):
        """Test that getting an unregistered plugin name raises PluginRegistryError."""
        with self.assertRaises(PluginRegistryError):
            PluginRegistry.get("nonexistent_portal")


if __name__ == "__main__":
    unittest.main()
