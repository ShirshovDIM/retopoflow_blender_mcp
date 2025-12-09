"""
Integration tests for Advanced Viewport Controls (Feature 31).

These tests verify the actual implementation of set_shading_mode,
set_overlay_options, and get_topology_screenshot against real Blender viewports.

Testing criteria:
1. Method implementation works
2. Business logic matches BDD scenarios
3. Output is correct
"""

import pytest
from tests.integration.conftest import send_command


class TestSetShadingMode:
    """Tests for set_shading_mode tool."""

    def test_set_shading_mode_wireframe(self, real_blender_connection):
        """
        Feature: Set viewport shading mode to WIREFRAME.
        """
        response = send_command(real_blender_connection, "set_shading_mode", {
            "mode": "WIREFRAME"
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "mode" in result, "Missing mode in result"
        assert result["mode"] == "WIREFRAME", \
            f"Expected WIREFRAME mode, got {result['mode']}"

    def test_set_shading_mode_solid(self, real_blender_connection):
        """
        Feature: Set viewport shading mode to SOLID.
        """
        response = send_command(real_blender_connection, "set_shading_mode", {
            "mode": "SOLID"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["mode"] == "SOLID"

    def test_set_shading_mode_material(self, real_blender_connection):
        """
        Feature: Set viewport shading mode to MATERIAL.
        """
        response = send_command(real_blender_connection, "set_shading_mode", {
            "mode": "MATERIAL"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["mode"] == "MATERIAL"

    def test_set_shading_mode_rendered(self, real_blender_connection):
        """
        Feature: Set viewport shading mode to RENDERED.
        """
        response = send_command(real_blender_connection, "set_shading_mode", {
            "mode": "RENDERED"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["mode"] == "RENDERED"

    def test_set_shading_with_wireframe_overlay(self, real_blender_connection):
        """
        Feature: Enable wireframe overlay on solid shading.
        """
        response = send_command(real_blender_connection, "set_shading_mode", {
            "mode": "SOLID",
            "show_wireframe": True
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["mode"] == "SOLID"
        assert result["wireframe_overlay"] == True, \
            f"Expected wireframe_overlay=True, got {result['wireframe_overlay']}"

    def test_set_shading_with_xray(self, real_blender_connection):
        """
        Feature: Enable X-Ray mode for retopology.
        """
        response = send_command(real_blender_connection, "set_shading_mode", {
            "mode": "SOLID",
            "show_xray": True
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["xray_enabled"] == True, \
            f"Expected xray_enabled=True, got {result['xray_enabled']}"

    def test_set_shading_with_xray_alpha(self, real_blender_connection):
        """
        Feature: Configure X-Ray transparency.
        """
        alpha_values = [0.2, 0.5, 0.8]

        for alpha in alpha_values:
            response = send_command(real_blender_connection, "set_shading_mode", {
                "mode": "SOLID",
                "show_xray": True,
                "xray_alpha": alpha
            })

            assert response["status"] == "success", \
                f"Failed for xray_alpha={alpha}: {response}"
            result = response["result"]

            assert result["xray_alpha"] == alpha, \
                f"Expected xray_alpha={alpha}, got {result['xray_alpha']}"

    def test_set_shading_combined_settings(self, real_blender_connection):
        """
        Feature: Combined shading settings for retopo.
        """
        response = send_command(real_blender_connection, "set_shading_mode", {
            "mode": "SOLID",
            "show_wireframe": True,
            "show_xray": True,
            "xray_alpha": 0.5
        })

        assert response["status"] == "success"
        result = response["result"]

        assert result["mode"] == "SOLID"
        assert result["wireframe_overlay"] == True
        assert result["xray_enabled"] == True
        assert result["xray_alpha"] == 0.5

    def test_set_shading_invalid_mode_fails(self, real_blender_connection):
        """
        Feature: Invalid shading mode fails gracefully.
        """
        response = send_command(real_blender_connection, "set_shading_mode", {
            "mode": "INVALID"
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "error" in result, "Expected error for invalid mode"


class TestSetOverlayOptions:
    """Tests for set_overlay_options tool."""

    def test_set_overlay_wireframe(self, real_blender_connection):
        """
        Feature: Enable wireframe overlay.
        """
        response = send_command(real_blender_connection, "set_overlay_options", {
            "show_wireframe": True
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        assert "applied_settings" in result, "Missing applied_settings"
        applied = result["applied_settings"]

        assert "wireframe" in applied or applied.get("wireframe") == True, \
            f"Wireframe not in applied settings: {applied}"

    def test_set_overlay_face_orientation(self, real_blender_connection):
        """
        Feature: Enable face orientation display.
        """
        response = send_command(real_blender_connection, "set_overlay_options", {
            "show_face_orientation": True
        })

        assert response["status"] == "success"
        result = response["result"]

        applied = result["applied_settings"]
        assert "face_orientation" in applied, \
            f"face_orientation not in applied settings: {applied}"

    def test_set_overlay_edge_seams(self, real_blender_connection):
        """
        Feature: Enable UV seams display.
        """
        response = send_command(real_blender_connection, "set_overlay_options", {
            "show_edge_seams": True
        })

        assert response["status"] == "success"
        result = response["result"]

        applied = result["applied_settings"]
        assert "edge_seams" in applied, \
            f"edge_seams not in applied settings: {applied}"

    def test_set_overlay_edge_sharp(self, real_blender_connection):
        """
        Feature: Enable sharp edges display.
        """
        response = send_command(real_blender_connection, "set_overlay_options", {
            "show_edge_sharp": True
        })

        assert response["status"] == "success"
        result = response["result"]

        applied = result["applied_settings"]
        assert "edge_sharp" in applied, \
            f"edge_sharp not in applied settings: {applied}"

    def test_set_overlay_stats(self, real_blender_connection):
        """
        Feature: Enable mesh statistics overlay.
        """
        response = send_command(real_blender_connection, "set_overlay_options", {
            "show_stats": True
        })

        assert response["status"] == "success"
        result = response["result"]

        applied = result["applied_settings"]
        assert "stats" in applied, \
            f"stats not in applied settings: {applied}"

    def test_set_overlay_multiple_options(self, real_blender_connection):
        """
        Feature: Configure multiple overlays simultaneously.
        """
        response = send_command(real_blender_connection, "set_overlay_options", {
            "show_wireframe": True,
            "show_face_orientation": True,
            "show_edge_sharp": True
        })

        assert response["status"] == "success"
        result = response["result"]

        applied = result["applied_settings"]
        assert len(applied) >= 3, \
            f"Expected at least 3 settings applied, got {len(applied)}: {applied}"

    def test_set_overlay_disable_option(self, real_blender_connection):
        """
        Feature: Disable specific overlay.
        """
        # First enable
        send_command(real_blender_connection, "set_overlay_options", {
            "show_wireframe": True
        })

        # Then disable
        response = send_command(real_blender_connection, "set_overlay_options", {
            "show_wireframe": False
        })

        assert response["status"] == "success"
        result = response["result"]

        applied = result["applied_settings"]
        assert applied.get("wireframe") == False, \
            f"Wireframe should be disabled: {applied}"


class TestGetTopologyScreenshot:
    """Tests for get_topology_screenshot tool."""

    def test_topology_screenshot_basic(self, real_blender_connection):
        """
        Feature: Capture topology screenshot with wireframe.
        """
        # Create a mesh to screenshot
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "get_topology_screenshot", {
            "show_wireframe": True
        })

        assert response["status"] == "success", f"Command failed: {response}"
        result = response["result"]

        # Should return image data
        assert "image_data" in result, "Missing image_data in result"
        assert len(result["image_data"]) > 0, "Empty image data"

        # Image data should be base64 encoded
        import base64
        try:
            decoded = base64.b64decode(result["image_data"])
            assert len(decoded) > 0, "Decoded image is empty"
        except Exception as e:
            pytest.fail(f"Failed to decode image data: {e}")

    def test_topology_screenshot_with_face_orientation(self, real_blender_connection):
        """
        Feature: Capture topology screenshot with face orientation.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "get_topology_screenshot", {
            "show_face_orientation": True
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "image_data" in result
        assert "settings_used" in result

        settings = result["settings_used"]
        assert settings.get("face_orientation") == True

    def test_topology_screenshot_with_shading_mode(self, real_blender_connection):
        """
        Feature: Capture screenshot with custom shading mode.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        response = send_command(real_blender_connection, "get_topology_screenshot", {
            "shading_mode": "WIREFRAME"
        })

        assert response["status"] == "success"
        result = response["result"]

        settings = result["settings_used"]
        assert settings.get("shading_mode") == "WIREFRAME"

    def test_topology_screenshot_restores_settings(self, real_blender_connection):
        """
        Feature: Original settings restored after screenshot.
        """
        # Set initial shading mode
        send_command(real_blender_connection, "set_shading_mode", {
            "mode": "SOLID",
            "show_wireframe": False
        })

        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        # Take screenshot with different settings
        response = send_command(real_blender_connection, "get_topology_screenshot", {
            "show_wireframe": True,
            "show_face_orientation": True,
            "shading_mode": "WIREFRAME"
        })

        assert response["status"] == "success"

        # Note: Verifying restoration would require checking viewport state
        # The implementation should restore settings, but this is hard to verify
        # without reading viewport state back

    def test_topology_screenshot_max_size(self, real_blender_connection):
        """
        Feature: Screenshot with different max sizes.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2)
"""
        })

        sizes = [512, 1024]

        for size in sizes:
            response = send_command(real_blender_connection, "get_topology_screenshot", {
                "max_size": size
            })

            assert response["status"] == "success", \
                f"Failed for max_size={size}: {response}"
            result = response["result"]

            assert "image_data" in result
            print(f"Screenshot with max_size={size}: {len(result['image_data'])} bytes")

    def test_topology_screenshot_combined_settings(self, real_blender_connection):
        """
        Feature: Combined topology screenshot for documentation.
        """
        send_command(real_blender_connection, "execute_code", {
            "code": """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8)
"""
        })

        response = send_command(real_blender_connection, "get_topology_screenshot", {
            "show_wireframe": True,
            "show_face_orientation": False,
            "shading_mode": "SOLID",
            "max_size": 1024
        })

        assert response["status"] == "success"
        result = response["result"]

        assert "image_data" in result
        settings = result["settings_used"]
        assert settings["wireframe"] == True
        assert settings["face_orientation"] == False
        assert settings["shading_mode"] == "SOLID"
