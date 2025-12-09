"""
Integration Tests for Features 37-42: API Optimization for Retopology Agent

Tests for new tools added in the 2025-12-08 optimization:
- Feature 37: get_selected_elements (P0)
- Feature 38: dissolve_selected (P0)
- Feature 39: select_by_criteria (P1)
- Feature 40: fix_ngons (P1)
- Feature 41: analyze_cylindrical_structure (P2)
- Feature 42: find_support_loops (P2)

These tests connect to a real Blender instance.
"""

import pytest
import json
from conftest import send_command


def get_result(response):
    """Extract actual result from wrapped response"""
    if isinstance(response, dict):
        if "result" in response:
            return response["result"]
    return response


# =============================================================================
# Feature 37: get_selected_elements
# =============================================================================

class TestGetSelectedElements:
    """Tests for get_selected_elements tool"""

    def test_get_selected_vertices_default_cube(self, real_blender_connection):
        """Get selected vertices from default cube in Edit Mode"""
        sock = real_blender_connection

        # Reset scene with default cube
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='VERT')
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.verts.ensure_lookup_table()
bm.verts[0].select = True
bm.verts[1].select = True
bm.verts[2].select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        # Call get_selected_elements
        response = send_command(sock, "get_selected_elements", {
            "mode": "VERT"
        })
        result = get_result(response)

        assert "error" not in result, f"Error: {result.get('error')}"
        assert result.get("success") == True
        assert result.get("count") == 3
        assert len(result.get("elements", [])) == 3

        # Check element structure
        elem = result["elements"][0]
        assert "index" in elem
        assert "co" in elem
        assert "valence" in elem

    def test_get_selected_edges(self, real_blender_connection):
        """Get selected edges with vertex pairs"""
        sock = real_blender_connection

        # Setup: select edges 0, 1
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='EDGE')
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.edges.ensure_lookup_table()
bm.edges[0].select = True
bm.edges[1].select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        response = send_command(sock, "get_selected_elements", {
            "mode": "EDGE"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("count") == 2

        elem = result["elements"][0]
        assert "verts" in elem
        assert len(elem["verts"]) == 2
        assert "length" in elem

    def test_get_selected_faces(self, real_blender_connection):
        """Get selected faces with area and normal"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='FACE')
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.faces.ensure_lookup_table()
bm.faces[0].select = True
bm.faces[1].select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        response = send_command(sock, "get_selected_elements", {
            "mode": "FACE"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("count") == 2

        elem = result["elements"][0]
        assert "area" in elem
        assert "center" in elem
        assert "normal" in elem
        assert "vert_count" in elem

    def test_get_selected_empty_returns_zero(self, real_blender_connection):
        """No selection returns count 0 and empty list"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
"""
        })

        response = send_command(sock, "get_selected_elements", {
            "mode": "VERT"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("count") == 0
        assert result.get("elements") == []

    def test_invalid_mode_returns_error(self, real_blender_connection):
        """Invalid mode parameter returns error"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
"""
        })

        response = send_command(sock, "get_selected_elements", {
            "mode": "INVALID"
        })
        result = get_result(response)

        assert "error" in result


# =============================================================================
# Feature 38: dissolve_selected
# =============================================================================

class TestDissolveSelected:
    """Tests for dissolve_selected tool"""

    def test_dissolve_vertices(self, real_blender_connection):
        """Dissolve selected vertices reduces vertex count"""
        sock = real_blender_connection

        # Create subdivided plane and select center vertices
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=2)
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='VERT')
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.verts.ensure_lookup_table()
# Select middle vertex
for v in bm.verts:
    if abs(v.co.x) < 0.1 and abs(v.co.y) < 0.1:
        v.select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        response = send_command(sock, "dissolve_selected", {
            "mode": "VERT"
        })
        result = get_result(response)

        assert "error" not in result, f"Error: {result.get('error')}"
        assert result.get("success") == True
        assert result.get("dissolved_count") >= 1

    def test_dissolve_edges(self, real_blender_connection):
        """Dissolve selected edges"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=2)
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='EDGE')
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.edges.ensure_lookup_table()
bm.edges[0].select = True
bm.edges[1].select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        response = send_command(sock, "dissolve_selected", {
            "mode": "EDGE"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True

    def test_dissolve_faces(self, real_blender_connection):
        """Dissolve selected faces"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=2)
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='FACE')
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.faces.ensure_lookup_table()
bm.faces[0].select = True
bm.faces[1].select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        response = send_command(sock, "dissolve_selected", {
            "mode": "FACE"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True

    def test_dissolve_no_selection_returns_error(self, real_blender_connection):
        """Dissolve with no selection returns error"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
"""
        })

        response = send_command(sock, "dissolve_selected", {
            "mode": "VERT"
        })
        result = get_result(response)

        assert "error" in result

    def test_dissolve_with_use_verts(self, real_blender_connection):
        """Dissolve edges with use_verts option"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=2)
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='EDGE')
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.edges.ensure_lookup_table()
bm.edges[0].select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        response = send_command(sock, "dissolve_selected", {
            "mode": "EDGE",
            "use_verts": True
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True


# =============================================================================
# Feature 39: select_by_criteria
# =============================================================================

class TestSelectByCriteria:
    """Tests for select_by_criteria tool"""

    def test_select_by_valence_range(self, real_blender_connection):
        """Select vertices by valence range"""
        sock = real_blender_connection

        # Cube vertices have valence 3
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(sock, "select_by_criteria", {
            "criteria": "valence",
            "min_value": 3,
            "max_value": 3
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        # All 8 cube vertices have valence 3
        assert result.get("selection_count") == 8

    def test_select_triangles_by_face_sides(self, real_blender_connection):
        """Select triangular faces"""
        sock = real_blender_connection

        # Create a triangulated mesh
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode='OBJECT')
"""
        })

        response = send_command(sock, "select_by_criteria", {
            "criteria": "face_sides",
            "min_value": 3,
            "max_value": 3
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        # 6 faces * 2 triangles = 12 triangles
        assert result.get("selection_count") == 12

    def test_select_ngons_by_face_sides(self, real_blender_connection):
        """Select n-gon faces (5+ sides)"""
        sock = real_blender_connection

        # Create mesh with ngon (circle with ngon fill)
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_circle_add(vertices=8, radius=1, fill_type='NGON')
"""
        })

        response = send_command(sock, "select_by_criteria", {
            "criteria": "face_sides",
            "min_value": 5
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        # Circle with 8 verts = 1 ngon
        assert result.get("selection_count") == 1

    def test_select_boundary_edges(self, real_blender_connection):
        """Select boundary edges (edges with only one face)"""
        sock = real_blender_connection

        # Plane has 4 boundary edges
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=2)
"""
        })

        response = send_command(sock, "select_by_criteria", {
            "criteria": "boundary"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert result.get("selection_count") == 4

    def test_select_by_area(self, real_blender_connection):
        """Select faces by area range"""
        sock = real_blender_connection

        # Cube faces have area 4 (2x2)
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(sock, "select_by_criteria", {
            "criteria": "area",
            "min_value": 3.5,
            "max_value": 4.5
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert result.get("selection_count") == 6

    def test_invalid_criteria_returns_error(self, real_blender_connection):
        """Invalid criteria returns error"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(sock, "select_by_criteria", {
            "criteria": "invalid_criteria"
        })
        result = get_result(response)

        assert "error" in result


# =============================================================================
# Feature 40: fix_ngons
# =============================================================================

class TestFixNgons:
    """Tests for fix_ngons tool"""

    def test_triangulate_ngons(self, real_blender_connection):
        """Triangulate n-gon faces"""
        sock = real_blender_connection

        # Create mesh with ngons
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_circle_add(vertices=8, radius=1, fill_type='NGON')
"""
        })

        response = send_command(sock, "fix_ngons", {
            "method": "triangulate"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert result.get("ngons_before") == 1
        assert result.get("ngons_after") == 0

    def test_poke_ngons(self, real_blender_connection):
        """Convert n-gons to triangles via poke (center vertex)"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_circle_add(vertices=6, radius=1, fill_type='NGON')
"""
        })

        response = send_command(sock, "fix_ngons", {
            "method": "poke"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert result.get("ngons_after") == 0

    def test_no_ngons_returns_message(self, real_blender_connection):
        """Mesh with no n-gons returns appropriate message"""
        sock = real_blender_connection

        # Cube has only quads
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(sock, "fix_ngons", {
            "method": "triangulate"
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert result.get("ngons_before") == 0
        assert "no n-gons" in result.get("message", "").lower()

    def test_fix_ngons_select_all(self, real_blender_connection):
        """Fix all n-gons in mesh with select_all=True"""
        sock = real_blender_connection

        # Create multiple ngons
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
# Create first circle
bpy.ops.mesh.primitive_circle_add(vertices=6, radius=1, fill_type='NGON', location=(0,0,0))
# Create second circle
bpy.ops.mesh.primitive_circle_add(vertices=8, radius=1, fill_type='NGON', location=(3,0,0))
# Join them
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.join()
"""
        })

        response = send_command(sock, "fix_ngons", {
            "method": "triangulate",
            "select_all": True
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert result.get("ngons_before") == 2
        assert result.get("ngons_after") == 0

    def test_invalid_method_returns_error(self, real_blender_connection):
        """Invalid method returns error"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_circle_add(vertices=6, radius=1, fill_type='NGON')
"""
        })

        response = send_command(sock, "fix_ngons", {
            "method": "invalid_method"
        })
        result = get_result(response)

        assert "error" in result


# =============================================================================
# Feature 41: analyze_cylindrical_structure
# =============================================================================

class TestAnalyzeCylindricalStructure:
    """Tests for analyze_cylindrical_structure tool"""

    def test_analyze_cylinder_edge_loop(self, real_blender_connection):
        """Analyze cylinder with selected edge loop"""
        sock = real_blender_connection

        # Create cylinder and select an edge loop
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1, depth=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='EDGE')
# Select edge loop at top
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.edges.ensure_lookup_table()
# Select top ring edges (top cap edges)
for edge in bm.edges:
    v0_z = edge.verts[0].co.z
    v1_z = edge.verts[1].co.z
    if abs(v0_z - 1.0) < 0.01 and abs(v1_z - 1.0) < 0.01:
        edge.select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        response = send_command(sock, "analyze_cylindrical_structure", {})
        result = get_result(response)

        assert "error" not in result, f"Error: {result.get('error')}"
        assert result.get("success") == True
        assert "segment_count" in result or "loop_vertex_count" in result
        assert "primary_axis" in result

    def test_analyze_cylinder_with_spacing(self, real_blender_connection):
        """Analyze cylinder with spacing analysis"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1, depth=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='EDGE')
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
bm.edges.ensure_lookup_table()
for edge in bm.edges:
    v0_z = edge.verts[0].co.z
    v1_z = edge.verts[1].co.z
    if abs(v0_z - 1.0) < 0.01 and abs(v1_z - 1.0) < 0.01:
        edge.select = True
bmesh.update_edit_mesh(bpy.context.active_object.data)
"""
        })

        response = send_command(sock, "analyze_cylindrical_structure", {
            "analyze_spacing": True
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True

    def test_no_selection_returns_error(self, real_blender_connection):
        """No selection returns error"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1, depth=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
"""
        })

        response = send_command(sock, "analyze_cylindrical_structure", {})
        result = get_result(response)

        assert "error" in result

    def test_flat_mesh_not_cylindrical(self, real_blender_connection):
        """Flat planar mesh returns appropriate result"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.select_mode(type='EDGE')
"""
        })

        response = send_command(sock, "analyze_cylindrical_structure", {})
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        # Should indicate not cylindrical or have low variance
        assert "is_cylindrical" in result


# =============================================================================
# Feature 42: find_support_loops
# =============================================================================

class TestFindSupportLoops:
    """Tests for find_support_loops tool"""

    def test_find_loops_by_angle(self, real_blender_connection):
        """Find edge loops at angle boundaries"""
        sock = real_blender_connection

        # Cube has 90-degree angles at edges
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(sock, "find_support_loops", {
            "min_angle": 30
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert "angle_edges" in result
        assert "total_angle_edges" in result
        # All cube edges should have ~90 degree angles
        assert result.get("total_angle_edges") >= 12

    def test_find_loops_near_sharp(self, real_blender_connection):
        """Find loops near sharp-marked edges"""
        sock = real_blender_connection

        # Create cube and mark some edges as sharp
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.mark_sharp()
bpy.ops.object.mode_set(mode='OBJECT')
"""
        })

        response = send_command(sock, "find_support_loops", {
            "near_sharp": True
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert "sharp_edges" in result
        assert result.get("total_sharp_edges") >= 1

    def test_smooth_mesh_no_support_needed(self, real_blender_connection):
        """Smooth mesh may not need support loops"""
        sock = real_blender_connection

        # UV sphere is smooth
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8)
"""
        })

        response = send_command(sock, "find_support_loops", {
            "min_angle": 60,  # High threshold
            "near_sharp": False
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        # Sphere should have few high-angle edges

    def test_find_support_candidates(self, real_blender_connection):
        """Find support loop candidates near sharp edges"""
        sock = real_blender_connection

        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
# Subdivide to create more topology
bpy.ops.mesh.subdivide(number_cuts=1)
bpy.ops.mesh.select_all(action='DESELECT')
# Mark original cube edges as sharp
import bmesh
bm = bmesh.from_edit_mesh(bpy.context.active_object.data)
for edge in bm.edges:
    # Longer edges are original cube edges
    if edge.calc_length() > 1.5:
        edge.smooth = False
bmesh.update_edit_mesh(bpy.context.active_object.data)
bpy.ops.object.mode_set(mode='OBJECT')
"""
        })

        response = send_command(sock, "find_support_loops", {
            "min_angle": 30,
            "near_sharp": True
        })
        result = get_result(response)

        assert "error" not in result
        assert result.get("success") == True
        assert "support_candidates" in result


# =============================================================================
# Cross-feature Integration Tests
# =============================================================================

class TestIntegration:
    """Integration tests combining multiple features"""

    def test_select_and_dissolve_workflow(self, real_blender_connection):
        """Select by criteria, verify selection"""
        sock = real_blender_connection

        # Create subdivided plane
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=2)
bpy.ops.object.mode_set(mode='OBJECT')
"""
        })

        # Select by boundary
        response = send_command(sock, "select_by_criteria", {
            "criteria": "boundary"
        })
        result = get_result(response)

        assert result.get("success") == True
        boundary_count = result.get("selection_count", 0)
        assert boundary_count > 0

    def test_get_elements_and_fix_ngons(self, real_blender_connection):
        """Get selected elements, identify ngons, fix them"""
        sock = real_blender_connection

        # Create mesh with ngon
        send_command(sock, "execute_code", {
            "code": """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_circle_add(vertices=6, radius=1, fill_type='NGON')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.select_mode(type='FACE')
"""
        })

        # Get selected faces
        response = send_command(sock, "get_selected_elements", {
            "mode": "FACE"
        })
        result = get_result(response)

        assert result.get("count") == 1
        assert result["elements"][0]["vert_count"] == 6  # 6-gon

        # Fix the ngon
        response = send_command(sock, "fix_ngons", {
            "method": "triangulate"
        })
        result = get_result(response)

        assert result.get("ngons_fixed") == 1
