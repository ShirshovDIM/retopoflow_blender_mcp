"""
External Service Integrations

This package contains integrations with external services:
- PolyHaven: Asset library (HDRIs, textures, models)
- Sketchfab: 3D model marketplace
- Hyper3D Rodin: AI-powered 3D model generation
"""

from .polyhaven import *
from .sketchfab import *
from .hyper3d import *

__all__ = [
    # PolyHaven
    'get_polyhaven_status',
    'get_polyhaven_categories',
    'search_polyhaven_assets',
    'download_polyhaven_asset',
    'set_texture',
    # Sketchfab
    'get_sketchfab_status',
    'search_sketchfab_models',
    'download_sketchfab_model',
    # Hyper3D
    'get_hyper3d_status',
    'generate_hyper3d_model_via_text',
    'generate_hyper3d_model_via_images',
    'poll_rodin_job_status',
    'import_generated_asset',
]
