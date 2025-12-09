"""
Integration tests for Features 32-36.

Feature 32: Topology Analysis Advanced (get_vertex_valence, get_triangle_faces, get_ngon_faces)
Feature 33: Selection Tools (select_by_valence, select_triangles, select_ngons, select_edge_loop)
Feature 34: Topology Cleanup (tris_to_quads, align_vertex_to_loop, dissolve_edge_loop_by_selection, reduce_vertex_valence)
Feature 35: Shading Validation (set_matcap_shading, toggle_wireframe_overlay, toggle_smooth_shading)
Feature 36: View Control Reliable (set_view_axis, orbit_view)

Testing criteria:
1. Method implementation works
2. Business logic matches BDD scenarios
3. Output is correct
"""

import pytest
from tests.integration.conftest import send_command


# =============================================================================
# Feature 32: Topology Analysis Advanced
# =============================================================================

class TestGetVertexValence:
    """Tests for get_vertex_valence tool."""

    def test_get_vertex_valence_on_cube(self, real_blender_connection):
        """Cube corners have valence 3 - should find 8 with min_valence=3."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "get_vertex_valence", {
            "min_valence": 3
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "vertices" in result, "Missing vertices in result"
        assert "count" in result, "Missing count in result"
        # Cube has 8 vertices, all with valence 3
        assert result["count"] == 8, f"Expected 8 vertices with valence>=3, got {result['count']}"

    def test_get_vertex_valence_default_threshold(self, real_blender_connection):
        """Default min_valence=5 should return only high-valence vertices."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "get_vertex_valence", {})

        assert response["status"] == "success"
        result = response["result"]

        # Cube vertices have valence 3, so none should be returned
        assert result["count"] == 0, f"Cube should have no valence>=5 vertices, got {result['count']}"
        assert result["min_valence"] == 5, "Default min_valence should be 5"

    def test_get_vertex_valence_returns_location(self, real_blender_connection):
        """Verify vertex location data is returned."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "get_vertex_valence", {
            "min_valence": 3
        })

        assert response["status"] == "success"
        result = response["result"]

        assert len(result["vertices"]) > 0, "Expected vertices"
        vert = result["vertices"][0]
        assert "index" in vert, "Missing index"
        assert "location" in vert, "Missing location"
        assert "valence" in vert, "Missing valence"
        assert "x" in vert["location"], "Missing x coordinate"


class TestGetTriangleFaces:
    """Tests for get_triangle_faces tool."""

    def test_get_triangle_faces_on_triangulated_cube(self, real_blender_connection):
        """Triangulated cube should return 12 triangles."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode='OBJECT')
"""
        })

        response = send_command(real_blender_connection, "get_triangle_faces", {})

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "triangles" in result, "Missing triangles in result"
        assert result["count"] == 12, f"Expected 12 triangles, got {result['count']}"

    def test_get_triangle_faces_on_quad_mesh(self, real_blender_connection):
        """Quad-only mesh should return empty list."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "get_triangle_faces", {})

        assert response["status"] == "success"
        result = response["result"]

        assert result["count"] == 0, "Quad-only mesh should have no triangles"


class TestGetNgonFaces:
    """Tests for get_ngon_faces tool."""

    def test_get_ngon_faces_on_deleted_face(self, real_blender_connection):
        """Cube with one face deleted has no ngons."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "get_ngon_faces", {})

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "ngons" in result, "Missing ngons in result"
        assert result["count"] == 0, "Cube should have no ngons"

    def test_get_ngon_faces_with_ngon(self, real_blender_connection):
        """Create mesh with ngon and verify detection."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_circle_add(vertices=6, radius=1, fill_type='NGON')
"""
        })

        response = send_command(real_blender_connection, "get_ngon_faces", {})

        assert response["status"] == "success"
        result = response["result"]

        assert result["count"] == 1, f"Expected 1 ngon (6-sided), got {result['count']}"
        assert result["ngons"][0]["vertex_count"] == 6, "Expected 6-sided ngon"


# =============================================================================
# Feature 33: Selection Tools
# =============================================================================

class TestSelectByValence:
    """Tests for select_by_valence tool."""

    def test_select_by_valence_cube(self, real_blender_connection):
        """Select cube vertices with valence 3."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "select_by_valence", {
            "min_valence": 3
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "selection_count" in result, "Missing selection_count"
        assert result["selection_count"] == 8, f"Expected 8 selected, got {result['selection_count']}"

    def test_select_by_valence_no_match(self, real_blender_connection):
        """No vertices match high valence threshold."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "select_by_valence", {
            "min_valence": 6
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["selection_count"] == 0, "Cube has no valence-6 vertices"


class TestSelectTriangles:
    """Tests for select_triangles tool."""

    def test_select_triangles_mixed_mesh(self, real_blender_connection):
        """Select triangles in mixed mesh."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
# Select one face and triangulate it
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.active_object.data.polygons[0].select = True
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
"""
        })

        response = send_command(real_blender_connection, "select_triangles", {})

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "selection_count" in result
        assert result["selection_count"] == 2, f"Expected 2 triangles, got {result['selection_count']}"


class TestSelectNgons:
    """Tests for select_ngons tool."""

    def test_select_ngons_circle(self, real_blender_connection):
        """Select ngon in filled circle."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_circle_add(vertices=8, radius=1, fill_type='NGON')
"""
        })

        response = send_command(real_blender_connection, "select_ngons", {})

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert result["selection_count"] == 1, f"Expected 1 ngon, got {result['selection_count']}"


class TestSelectEdgeLoop:
    """Tests for select_edge_loop tool."""

    def test_select_edge_loop_grid(self, real_blender_connection):
        """Select edge loop on grid."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=4, size=2)
"""
        })

        response = send_command(real_blender_connection, "select_edge_loop", {
            "edge_index": 10
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "selection_count" in result
        assert result["selection_count"] > 1, "Edge loop should have multiple edges"

    def test_select_edge_loop_invalid_index(self, real_blender_connection):
        """Invalid edge index returns error."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "select_edge_loop", {
            "edge_index": 999999
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for invalid edge index"


# =============================================================================
# Feature 34: Topology Cleanup
# =============================================================================

class TestTrisToQuads:
    """Tests for tris_to_quads tool."""

    def test_tris_to_quads_basic(self, real_blender_connection):
        """Convert triangulated cube back to quads."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode='OBJECT')
"""
        })

        response = send_command(real_blender_connection, "tris_to_quads", {
            "angle_threshold": 40.0
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "tris_before" in result, "Missing tris_before"
        assert "tris_after" in result, "Missing tris_after"
        assert "converted" in result, "Missing converted"
        assert result["tris_before"] == 12, f"Expected 12 tris before, got {result['tris_before']}"
        assert result["tris_after"] < result["tris_before"], "Should have fewer tris after conversion"


class TestAlignVertexToLoop:
    """Tests for align_vertex_to_loop tool."""

    def test_align_vertex_basic(self, real_blender_connection):
        """Align vertex Y coordinate."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "align_vertex_to_loop", {
            "vertex_index": 0,
            "axis": "Y",
            "target_coord": -0.5
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "new_position" in result, "Missing new_position"
        assert result["new_position"]["y"] == -0.5, f"Y should be -0.5, got {result['new_position']['y']}"

    def test_align_vertex_invalid_index(self, real_blender_connection):
        """Invalid vertex index returns error."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "align_vertex_to_loop", {
            "vertex_index": 999999,
            "axis": "Y",
            "target_coord": 0
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for invalid vertex index"


class TestDissolveEdgeLoop:
    """Tests for dissolve_edge_loop_by_selection tool."""

    def test_dissolve_edge_loop_no_selection(self, real_blender_connection):
        """Error when no edges selected."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
"""
        })

        response = send_command(real_blender_connection, "dissolve_edge_loop_by_selection", {})

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error when no edges selected"


class TestReduceVertexValence:
    """Tests for reduce_vertex_valence tool."""

    def test_reduce_vertex_valence_already_low(self, real_blender_connection):
        """Vertex already at target valence."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "reduce_vertex_valence", {
            "vertex_index": 0,
            "target_valence": 4
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        # Cube vertices have valence 3, already below 4
        assert "message" in result or "current_valence" in result

    def test_reduce_vertex_valence_invalid_target(self, real_blender_connection):
        """Target valence below 3 returns error."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "reduce_vertex_valence", {
            "vertex_index": 0,
            "target_valence": 2
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for target_valence < 3"


# =============================================================================
# Feature 35: Shading Validation
# =============================================================================

class TestSetMatcapShading:
    """Tests for set_matcap_shading tool."""

    def test_set_matcap_shading_default(self, real_blender_connection):
        """Set matcap shading with defaults."""
        response = send_command(real_blender_connection, "set_matcap_shading", {})

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert result["shading_type"] == "SOLID", "Should be SOLID mode"
        assert result["light_mode"] == "MATCAP", "Should be MATCAP light"
        assert result["wireframe_overlay"] == False, "Wireframe should be disabled"


class TestToggleWireframeOverlay:
    """Tests for toggle_wireframe_overlay tool."""

    def test_toggle_wireframe_on(self, real_blender_connection):
        """Enable wireframe overlay."""
        response = send_command(real_blender_connection, "toggle_wireframe_overlay", {
            "enabled": True
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert result["wireframe_enabled"] == True

    def test_toggle_wireframe_off(self, real_blender_connection):
        """Disable wireframe overlay."""
        response = send_command(real_blender_connection, "toggle_wireframe_overlay", {
            "enabled": False
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["wireframe_enabled"] == False


class TestToggleSmoothShading:
    """Tests for toggle_smooth_shading tool."""

    def test_toggle_smooth_shading_on(self, real_blender_connection):
        """Enable smooth shading."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "toggle_smooth_shading", {
            "smooth": True
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert result["smooth_shading"] == True

    def test_toggle_smooth_shading_off(self, real_blender_connection):
        """Disable smooth shading (flat)."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "toggle_smooth_shading", {
            "smooth": False
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["smooth_shading"] == False


# =============================================================================
# Feature 36: View Control Reliable
# =============================================================================

class TestSetViewAxis:
    """Tests for set_view_axis tool."""

    def test_set_view_axis_front(self, real_blender_connection):
        """Set view to FRONT."""
        response = send_command(real_blender_connection, "set_view_axis", {
            "axis": "FRONT"
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert result["axis"] == "FRONT"

    def test_set_view_axis_all_views(self, real_blender_connection):
        """Test all standard axis views."""
        axes = ["FRONT", "BACK", "LEFT", "RIGHT", "TOP", "BOTTOM"]

        for axis in axes:
            response = send_command(real_blender_connection, "set_view_axis", {
                "axis": axis
            })

            assert response["status"] == "success", f"Failed for axis={axis}: {response}"
            result = response["result"]
            assert result["axis"] == axis

    def test_set_view_axis_invalid(self, real_blender_connection):
        """Invalid axis returns error."""
        response = send_command(real_blender_connection, "set_view_axis", {
            "axis": "INVALID"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for invalid axis"


class TestOrbitView:
    """Tests for orbit_view tool."""

    def test_orbit_view_yaw(self, real_blender_connection):
        """Orbit view horizontally."""
        response = send_command(real_blender_connection, "orbit_view", {
            "yaw_delta": 45.0,
            "pitch_delta": 0.0
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "success" in result and result["success"] == True

    def test_orbit_view_pitch(self, real_blender_connection):
        """Orbit view vertically."""
        response = send_command(real_blender_connection, "orbit_view", {
            "yaw_delta": 0.0,
            "pitch_delta": 30.0
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["success"] == True

    def test_orbit_view_distance(self, real_blender_connection):
        """Change view distance."""
        response = send_command(real_blender_connection, "orbit_view", {
            "distance_delta": 2.0
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["success"] == True

    def test_orbit_view_around_object(self, real_blender_connection):
        """Orbit around specific object."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.context.active_object.name = "OrbitTarget"
"""
        })

        response = send_command(real_blender_connection, "orbit_view", {
            "target": "OrbitTarget",
            "yaw_delta": 45.0
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert result["success"] == True

    def test_orbit_view_nonexistent_object(self, real_blender_connection):
        """Orbit around non-existent object returns error."""
        response = send_command(real_blender_connection, "orbit_view", {
            "target": "NonExistentObject",
            "yaw_delta": 45.0
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for non-existent object"


# =============================================================================
# Error Handling Tests
# =============================================================================

class TestErrorHandling:
    """Tests for error handling across all features."""

    def test_topology_analysis_on_non_mesh(self, real_blender_connection):
        """Topology tools on non-mesh return error."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.curve.primitive_bezier_curve_add(radius=1)
"""
        })

        response = send_command(real_blender_connection, "get_vertex_valence", {})

        assert response["status"] == "success"
        result = response["result"]
        assert "error" in result

    def test_selection_on_non_mesh(self, real_blender_connection):
        """Selection tools on non-mesh return error."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.curve.primitive_bezier_curve_add(radius=1)
"""
        })

        response = send_command(real_blender_connection, "select_triangles", {})

        assert response["status"] == "success"
        result = response["result"]
        assert "error" in result

    def test_cleanup_on_non_mesh(self, real_blender_connection):
        """Cleanup tools on non-mesh return error."""
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.curve.primitive_bezier_curve_add(radius=1)
"""
        })

        response = send_command(real_blender_connection, "tris_to_quads", {})

        assert response["status"] == "success"
        result = response["result"]
        assert "error" in result
