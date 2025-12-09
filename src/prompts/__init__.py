"""
MCP Prompts

This package contains guided workflow prompts for various Blender tasks.
Prompts provide step-by-step guidance to users.

DO NOT define prompts directly in server.py - define them here and import.

Structure:
- retopo.py: Retopology workflow guidance
- asset_creation.py: Asset creation strategy
"""

from .retopo import retopo_pipeline
from .asset_creation import asset_creation_strategy

__all__ = [
    'retopo_pipeline',
    'asset_creation_strategy',
]
