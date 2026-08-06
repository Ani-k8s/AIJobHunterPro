"""Job Portal Plugins Package.

Exports BasePlugin, PluginRegistry, and automatically registers concrete portal plugins:
- LinkedIn
- Greenhouse
- Lever
- Workday
- Indeed
- Foundit
- Naukri
"""

from app.plugins.base_plugin import BasePlugin, JobListing
from app.plugins.foundit import FounditPlugin
from app.plugins.greenhouse import GreenhousePlugin
from app.plugins.indeed import IndeedPlugin
from app.plugins.lever import LeverPlugin
from app.plugins.linkedin import LinkedInPlugin
from app.plugins.naukri import NaukriPlugin
from app.plugins.registry import PluginRegistry, PluginRegistryError
from app.plugins.workday import WorkdayPlugin

# Auto-register standard portal plugins
for _plugin in (
    LinkedInPlugin(),
    GreenhousePlugin(),
    LeverPlugin(),
    WorkdayPlugin(),
    IndeedPlugin(),
    FounditPlugin(),
    NaukriPlugin(),
):
    PluginRegistry.register(_plugin)

__all__ = [
    "BasePlugin",
    "JobListing",
    "PluginRegistry",
    "PluginRegistryError",
    "LinkedInPlugin",
    "GreenhousePlugin",
    "LeverPlugin",
    "WorkdayPlugin",
    "IndeedPlugin",
    "FounditPlugin",
    "NaukriPlugin",
]
