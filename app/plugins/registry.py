"""Portal Plugin Registry Module.

Provides singleton lookup, discovery, and registration of portal plugins.
"""

from typing import Type

from loguru import logger

from app.core.exceptions import AIJobHunterError
from app.plugins.base_plugin import BasePlugin


class PluginRegistryError(AIJobHunterError):
    """Raised when plugin registration or retrieval fails."""


class PluginRegistry:
    """Registry class for discovering and instantiating job portal plugins."""

    _plugins: dict[str, BasePlugin] = {}

    @classmethod
    def register(cls, plugin: BasePlugin) -> None:
        """Register a portal plugin instance.

        Args:
            plugin: Instantiated subclass of BasePlugin.
        """
        name = plugin.portal_name.lower()
        cls._plugins[name] = plugin
        logger.info(f"Registered job portal plugin: '{name}' ({plugin.__class__.__name__})")

    @classmethod
    def get(cls, portal_name: str) -> BasePlugin:
        """Get a registered plugin instance by portal name.

        Args:
            portal_name: Portal key (e.g. 'linkedin', 'greenhouse').

        Returns:
            BasePlugin: Registered plugin instance.

        Raises:
            PluginRegistryError: If no plugin is registered under portal_name.
        """
        name = portal_name.lower()
        if name not in cls._plugins:
            registered_names = list(cls._plugins.keys())
            raise PluginRegistryError(
                f"No plugin registered for portal '{portal_name}'. "
                f"Available plugins: {registered_names}"
            )
        return cls._plugins[name]

    @classmethod
    def list_plugins(cls) -> list[str]:
        """Return list of registered portal names.

        Returns:
            list[str]: Sorted list of registered portal key names.
        """
        return sorted(list(cls._plugins.keys()))

    @classmethod
    def clear(cls) -> None:
        """Clear all registered plugins (used mainly in unit testing)."""
        cls._plugins.clear()
