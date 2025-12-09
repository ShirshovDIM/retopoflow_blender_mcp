"""
Integration Handlers

Business logic for third-party service integrations (Polyhaven, Sketchfab, Hyper3D).
These handlers run inside Blender and interact with external APIs.
"""

from .polyhaven import (
    get_polyhaven_categories,
    search_polyhaven_assets,
    download_polyhaven_asset,
    set_texture,
    get_polyhaven_status
)
from .sketchfab import (
    get_sketchfab_status,
    search_sketchfab_models,
    download_sketchfab_model
)
from .hyper3d import (
    get_hyper3d_status,
    create_rodin_job,
    poll_rodin_job_status,
    import_generated_asset
)

__all__ = [
    # Polyhaven
    'get_polyhaven_categories',
    'search_polyhaven_assets',
    'download_polyhaven_asset',
    'set_texture',
    'get_polyhaven_status',
    # Sketchfab
    'get_sketchfab_status',
    'search_sketchfab_models',
    'download_sketchfab_model',
    # Hyper3D
    'get_hyper3d_status',
    'create_rodin_job',
    'poll_rodin_job_status',
    'import_generated_asset',
]
