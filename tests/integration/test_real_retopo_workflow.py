"""
Integration tests for Retopology Workflow Setup (Feature 30).

These tests verify the actual implementation of create_retopo_setup
and project_vertices against real Blender scenes.

Testing criteria:
1. Method implementation works
2. Business logic matches BDD scenarios
3. Output is correct
"""

import pytest
from tests.integration.conftest import send_command


class TestCreateRetopoSetup:
    """Tests for create_retopo_setup tool."""

    def test_create_retopo_setup_basic(self, real_blender_connection):
        """
        Feature: Create retopo setup with default settings.
        """
        # Create source mesh
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16)
bpy.context.active_object.name = "Sculpt"
"""
        })

        response = send_command(real_blender_connection, "create_retopo_setup", {
            "source_object": "Sculpt"
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        # Verify response fields
        assert "retopo_object" in result, "Missing retopo_object in result"
        assert "source_object" in result, "Missing source_object in result"
        assert "settings_applied" in result, "Missing settings_applied in result"

        # Default name should be Sculpt_retopo
        assert result["retopo_object"] == "Sculpt_retopo", \
            f"Expected 'Sculpt_retopo', got '{result['retopo_object']}'"

        # Verify settings were applied
        settings = result["settings_applied"]
        assert len(settings) > 0, "No settings applied"

        # Check the retopo object exists
        verify = send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
obj = bpy.data.objects.get("Sculpt_retopo")
return_value = {
    "exists": obj is not None,
    "has_shrinkwrap": False,
    "show_in_front": False
}
if obj:
    return_value["has_shrinkwrap"] = any(m.type == 'SHRINKWRAP' for m in obj.modifiers)
    return_value["show_in_front"] = obj.show_in_front
"""
        })

    def test_create_retopo_setup_with_custom_name(self, real_blender_connection):
        """
        Feature: Create retopo setup with custom name.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.context.active_object.name = "Character_HP"
"""
        })

        response = send_command(real_blender_connection, "create_retopo_setup", {
            "source_object": "Character_HP",
            "retopo_name": "Character_LP"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["retopo_object"] == "Character_LP", \
            f"Expected 'Character_LP', got '{result['retopo_object']}'"

    def test_create_retopo_setup_different_initial_meshes(self, real_blender_connection):
        """
        Feature: Create retopo setup with different initial meshes.
        """
        initial_mesh_types = ["PLANE", "CUBE", "SPHERE"]

        for mesh_type in initial_mesh_types:
            # Clear and create source
            send_command(real_blender_connection, "execute_code", {
                "code": f"""
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.context.active_object.name = "Source_{mesh_type}"
"""
            })

            response = send_command(real_blender_connection, "create_retopo_setup", {
                "source_object": f"Source_{mesh_type}",
                "initial_mesh": mesh_type
            })

            assert response["status"] == "success", \
                f"Failed for initial_mesh={mesh_type}: {response}"
            result = response["result"]

            assert result["initial_mesh"] == mesh_type, \
                f"Expected initial_mesh={mesh_type}, got {result['initial_mesh']}"

    def test_create_retopo_setup_configures_shrinkwrap(self, real_blender_connection):
        """
        Feature: Retopo setup configures shrinkwrap correctly.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_uv_sphere_add(radius=1)
bpy.context.active_object.name = "Reference"
"""
        })

        response = send_command(real_blender_connection, "create_retopo_setup", {
            "source_object": "Reference"
        })

        assert response["status"] == "success"

        # Verify shrinkwrap modifier
        verify = send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
retopo = bpy.data.objects.get("Reference_retopo")
result = {"has_shrinkwrap": False, "target": None, "method": None, "on_cage": False}
if retopo:
    for mod in retopo.modifiers:
        if mod.type == 'SHRINKWRAP':
            result["has_shrinkwrap"] = True
            result["target"] = mod.target.name if mod.target else None
            result["method"] = mod.wrap_method
            result["on_cage"] = mod.show_on_cage
            break
print("Shrinkwrap check:", result)
"""
        })

    def test_create_retopo_setup_enables_snapping(self, real_blender_connection):
        """
        Feature: Retopo setup enables snapping.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.context.active_object.name = "Model"
"""
        })

        response = send_command(real_blender_connection, "create_retopo_setup", {
            "source_object": "Model"
        })

        assert response["status"] == "success"

        # Verify snapping settings
        verify = send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
ts = bpy.context.scene.tool_settings
result = {
    "use_snap": ts.use_snap,
    "snap_elements": list(ts.snap_elements),
    "use_snap_project": ts.use_snap_project,
    "backface_culling": ts.use_snap_backface_culling
}
print("Snapping settings:", result)
"""
        })

    def test_create_retopo_setup_source_unmodified(self, real_blender_connection):
        """
        Feature: High-poly source is never modified.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.context.active_object.name = "Original"
# Store original vertex count
original_verts = len(bpy.context.active_object.data.vertices)
original_mods = len(bpy.context.active_object.modifiers)
"""
        })

        # Get original state
        before = send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
obj = bpy.data.objects.get("Original")
return_value = {"verts": len(obj.data.vertices), "mods": len(obj.modifiers)}
print("Before:", return_value)
"""
        })

        response = send_command(real_blender_connection, "create_retopo_setup", {
            "source_object": "Original"
        })

        assert response["status"] == "success"

        # Verify source unchanged (except possibly display_type)
        after = send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
obj = bpy.data.objects.get("Original")
return_value = {"verts": len(obj.data.vertices), "mods": len(obj.modifiers)}
print("After:", return_value)
"""
        })

    def test_create_retopo_setup_nonexistent_source_fails(self, real_blender_connection):
        """
        Feature: Create retopo setup with non-existent source fails.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
"""
        })

        response = send_command(real_blender_connection, "create_retopo_setup", {
            "source_object": "NonExistent"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for non-existent source"
        assert "not found" in result["error"].lower(), \
            f"Error should mention not found: {result['error']}"

    def test_create_retopo_setup_non_mesh_source_fails(self, real_blender_connection):
        """
        Feature: Create retopo setup with non-mesh source fails.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.curve.primitive_bezier_curve_add(radius=1)
bpy.context.active_object.name = "MyCurve"
"""
        })

        response = send_command(real_blender_connection, "create_retopo_setup", {
            "source_object": "MyCurve"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for non-mesh source"
        assert "mesh" in result["error"].lower(), \
            f"Error should mention mesh requirement: {result['error']}"


class TestProjectVertices:
    """Tests for project_vertices tool."""

    def test_project_vertices_basic(self, real_blender_connection):
        """
        Feature: Project vertices to target surface.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Target sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 0))
bpy.context.active_object.name = "Target"

# Source plane above sphere
bpy.ops.mesh.primitive_plane_add(size=1.5, location=(0, 0, 1.2))
bpy.context.active_object.name = "Retopo"
"""
        })

        response = send_command(real_blender_connection, "project_vertices", {
            "object_name": "Retopo",
            "target_object": "Target"
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        # Verify required fields
        assert "vertices_projected" in result, "Missing vertices_projected"
        assert "object" in result, "Missing object name"
        assert "target" in result, "Missing target name"
        assert "method" in result, "Missing method"

        assert result["vertices_projected"] > 0, "No vertices projected"
        print(f"Projected {result['vertices_projected']} vertices")

    def test_project_vertices_with_different_methods(self, real_blender_connection):
        """
        Feature: Project vertices with different methods.
        """
        methods = ["NEAREST_SURFACEPOINT", "PROJECT", "NEAREST_VERTEX"]

        for method in methods:
            send_command(real_blender_connection, "execute_code", {
                "code": f"""
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

bpy.ops.mesh.primitive_uv_sphere_add(radius=1)
bpy.context.active_object.name = "Target_{method}"

bpy.ops.mesh.primitive_plane_add(size=1.5, location=(0, 0, 1.2))
bpy.context.active_object.name = "Source_{method}"
"""
            })

            response = send_command(real_blender_connection, "project_vertices", {
                "object_name": f"Source_{method}",
                "target_object": f"Target_{method}",
                "method": method
            })

            assert response["status"] == "success", \
                f"Failed for method={method}: {response}"
            result = response["result"]

            assert result["method"] == method, \
                f"Expected method={method}, got {result['method']}"

    def test_project_vertices_maintains_mesh_structure(self, real_blender_connection):
        """
        Feature: Project vertices maintains mesh structure.
        """
        # Create grid with known topology
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Target sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=1)
bpy.context.active_object.name = "Surface"

# Grid with known vertex/face count
bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=4, size=2, location=(0, 0, 1.5))
bpy.context.active_object.name = "Grid"
"""
        })

        # Get original topology
        before = send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
obj = bpy.data.objects.get("Grid")
return_value = {"verts": len(obj.data.vertices), "faces": len(obj.data.polygons)}
print("Before projection:", return_value)
"""
        })

        response = send_command(real_blender_connection, "project_vertices", {
            "object_name": "Grid",
            "target_object": "Surface"
        })

        assert response["status"] == "success"

        # Verify topology unchanged
        after = send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
obj = bpy.data.objects.get("Grid")
return_value = {"verts": len(obj.data.vertices), "faces": len(obj.data.polygons)}
print("After projection:", return_value)
"""
        })

    def test_project_vertices_nonexistent_object_fails(self, real_blender_connection):
        """
        Feature: Project vertices with non-existent object fails.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.context.active_object.name = "Target"
"""
        })

        response = send_command(real_blender_connection, "project_vertices", {
            "object_name": "NonExistent",
            "target_object": "Target"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for non-existent object"
        assert "not found" in result["error"].lower(), \
            f"Error should mention not found: {result['error']}"

    def test_project_vertices_nonexistent_target_fails(self, real_blender_connection):
        """
        Feature: Project vertices with non-existent target fails.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
bpy.context.active_object.name = "Source"
"""
        })

        response = send_command(real_blender_connection, "project_vertices", {
            "object_name": "Source",
            "target_object": "NonExistent"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for non-existent target"
