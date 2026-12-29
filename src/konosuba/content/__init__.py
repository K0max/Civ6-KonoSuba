"""Collect game data in load order. Rendering and deployment are separate steps."""

from . import civilization, governors, leaders, messages, projects, relics
from .builder import colors, icons, scripts, texts

__all__ = ["colors", "icons", "scripts", "texts"]

for module in (civilization, leaders, projects, governors, relics, messages):
    module.register()
