# Blender MCP - Patch Notes

## Version 2.0 - Retopology Agent Optimization

**Date:** 2025-12-08

This release optimizes the Blender MCP API based on feedback from the retopology agent.
The API has been streamlined by removing unused integrations and tools, while adding
7 new tools specifically requested for retopology workflows.

---

## New Features (7 tools added)

### P0 - Critical Priority

#### 1. `get_selected_elements`
Returns currently selected mesh elements (vertices, edges, faces) with indices and positions.

| Layer | File Path |
|-------|-----------|
| Handler | `src/blender_handlers/selection.py:120` |
| Tools | `src/tools/selection_tools.py:148` |
| Server | `src/server.py` (@mcp.tool) |
| Addon | `addon.py:481` |
| BDD | `features/37_selected_elements.feature` |

#### 2. `get_mesh_statistics` (exists as `mesh_stats`)
Returns mesh statistics including vertex/edge/face counts and topology metrics.
*Already implemented - no changes needed.*

| Layer | File Path |
|-------|-----------|
| Handler | `src/blender_handlers/mesh_analysis.py:7` |
| Server | `src/server.py` (@mcp.tool mesh_stats) |

#### 3. `dissolve_selected`
Dissolves currently selected elements (vertices, edges, or faces) in Edit Mode.

| Layer | File Path |
|-------|-----------|
| Handler | `src/blender_handlers/mesh_ops.py:180` |
| Tools | `src/tools/mesh_ops.py:165` |
| Server | `src/server.py` (@mcp.tool) |
| Addon | `addon.py:457` |
| BDD | `features/38_dissolve_selected.feature` |

---

### P1 - High Priority

#### 4. `select_by_criteria`
Advanced selection tool supporting multiple criteria: face_count, edge_angle, area_threshold, loose_geometry.

| Layer | File Path |
|-------|-----------|
| Handler | `src/blender_handlers/selection.py:165` |
| Tools | `src/tools/selection_tools.py:195` |
| Server | `src/server.py` (@mcp.tool) |
| Addon | `addon.py:477` |
| BDD | `features/39_select_by_criteria.feature` |

#### 5. `fix_ngons`
Automatically fixes n-gon faces by converting them to quads/tris using best available method.

| Layer | File Path |
|-------|-----------|
| Handler | `src/blender_handlers/topology_cleanup.py:185` |
| Tools | `src/tools/topology_cleanup.py:168` |
| Server | `src/server.py` (@mcp.tool) |
| Addon | `addon.py:534` |
| BDD | `features/40_fix_ngons.feature` |

---

### P2 - Medium Priority

#### 6. `analyze_cylindrical_structure`
Analyzes cylindrical mesh regions from selected edge loop. Detects segment count,
loop structure, and axis orientation for cylindrical topology.

| Layer | File Path |
|-------|-----------|
| Handler | `src/blender_handlers/topology_analysis.py:168` |
| Tools | `src/tools/topology_analysis.py:323` |
| Server | `src/server.py:485` (@mcp.tool) |
| Addon | `addon.py:393` |
| BDD | `features/41_analyze_cylindrical_structure.feature` |

#### 7. `find_support_loops`
Finds edge loops suitable for subdivision support. Identifies loops near sharp edges
or at angle transitions for subdivision surface workflows.

| Layer | File Path |
|-------|-----------|
| Handler | `src/blender_handlers/topology_analysis.py:248` |
| Tools | `src/tools/topology_analysis.py:389` |
| Server | `src/server.py:506` (@mcp.tool) |
| Addon | `addon.py:397` |
| BDD | `features/42_find_support_loops.feature` |

---

## Removed Features

### Integrations Removed (8)

These third-party integrations were removed as they are not used by the retopology agent:

| Integration | Removed Files |
|-------------|---------------|
| PolyHaven | `src/tools/polyhaven.py`, `src/integrations/polyhaven/` |
| Sketchfab | `src/tools/sketchfab.py`, `src/integrations/sketchfab/` |
| Hyper3D Rodin | `src/tools/hyper3d.py`, `src/integrations/hyper3d/` |
| Hugging Face | `src/integrations/huggingface/` |
| Meshcapade | `src/integrations/meshcapade/` |
| Stability AI | `src/integrations/stability/` |
| Luma AI | `src/integrations/luma/` |
| OpenAI Shap-e | `src/integrations/openai_shape/` |

### Individual Tools Removed (12)

These tools were removed as they showed 0% usage by the retopology agent:

| Tool | Description |
|------|-------------|
| `create_object` | Create basic primitives |
| `modify_object` | Modify object properties |
| `set_material` | Set material on object |
| `render_scene` | Render current scene |
| `search_polyhaven` | Search PolyHaven assets |
| `download_polyhaven_asset` | Download from PolyHaven |
| `search_sketchfab` | Search Sketchfab models |
| `download_sketchfab_model` | Download from Sketchfab |
| `generate_hyper3d_model` | Generate 3D with Hyper3D |
| `import_model` | Import external model files |
| `export_model` | Export model to file |
| `manage_collections` | Manage Blender collections |

---

## Architecture

All new tools follow the three-layer architecture:

```
src/server.py          (@mcp.tool decorator - MCP interface)
       ↓
src/tools/*.py         (Tools layer - formatting & validation)
       ↓
src/blender_handlers/* (Handler layer - Blender API calls)
       ↓
addon.py               (Socket server in Blender)
```

---

## BDD Feature Files

All new features have corresponding BDD scenarios:

```
features/
├── 37_selected_elements.feature
├── 38_dissolve_selected.feature
├── 39_select_by_criteria.feature
├── 40_fix_ngons.feature
├── 41_analyze_cylindrical_structure.feature
└── 42_find_support_loops.feature
```

Feature files are also synced to: `D:\repos\agent_retopologist\features\`

---

## Migration Notes

- No breaking changes for retopology workflows
- Removed tools can be re-added if needed by reverting git changes
- All existing retopology tools remain functional
