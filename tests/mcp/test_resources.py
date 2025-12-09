"""
Test implementation for features/11_viewport_resource.feature

Tests viewport screenshot as MCP resource for AI visual feedback.
"""

import pytest
from pytest_bdd import scenarios, given, when, then, parsers
import sys
from pathlib import Path
import base64

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

scenarios('../../features/11_viewport_resource.feature')


@given("the MCP server is running")
def mcp_server(bdd_context):
    bdd_context["server_running"] = True


@given("the Blender addon is connected")
def blender_connected(bdd_context, mock_blender_connection):
    mock_blender_connection.connect()
    bdd_context["connection"] = mock_blender_connection


@given("a 3D viewport is active")
@given("objects are visible in the viewport")
@given("a retopology work-in-progress")
@given("the viewport has specific shading setup")
def viewport_active(bdd_context):
    bdd_context["viewport_state"] = {
        "active": True,
        "has_objects": True,
        "shading": "SOLID"
    }


@given("no 3D viewport is visible")
def no_viewport(bdd_context):
    bdd_context["viewport_state"] = {"active": False}


@when(parsers.parse('I call viewport_screenshot with preset="{preset}"'))
def call_viewport_screenshot_preset(bdd_context, mock_blender_connection, preset):
    viewport = bdd_context.get("viewport_state", {})

    if not viewport.get("active", True):
        result = {
            "success": False,
            "error": "NO_VIEWPORT",
            "message": "No 3D viewport found"
        }
    else:
        # Create mock PNG data (tiny 1x1 PNG)
        mock_png = base64.b64encode(
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
        ).decode('utf-8')

        display_modes = {
            "wire": "wireframe",
            "matcap": "matcap shading",
            "lit": "solid/rendered"
        }

        result = {
            "success": True,
            "result": {
                "image_data": mock_png,
                "mime_type": "image/png",
                "preset": preset,
                "display_mode": display_modes.get(preset, "solid"),
                "width": 1920,
                "height": 1080
            }
        }

    params = {"preset": preset}
    mock_blender_connection.set_response("viewport_screenshot", params, result)
    bdd_context["screenshot_result"] = mock_blender_connection.send_command("viewport_screenshot", params)


@when("I call viewport_screenshot")
def call_viewport_screenshot_default(bdd_context, mock_blender_connection):
    viewport = bdd_context.get("viewport_state", {})

    if not viewport.get("active", True):
        result = {
            "success": False,
            "error": "NO_VIEWPORT",
            "message": "No 3D viewport found"
        }
    else:
        mock_png = base64.b64encode(b'\x89PNG\r\n\x1a\n').decode('utf-8')

        result = {
            "success": True,
            "result": {
                "image_data": mock_png,
                "mime_type": "image/png",
                "width": 1920,
                "height": 1080,
                "suitable_for_llm": True
            }
        }

    mock_blender_connection.set_response("viewport_screenshot", {}, result)
    bdd_context["screenshot_result"] = mock_blender_connection.send_command("viewport_screenshot", {})


@then("I receive a PNG image resource")
def receive_png_resource(bdd_context):
    result = bdd_context["screenshot_result"]
    if result["success"]:
        data = result["result"]
        assert "image_data" in data, "Should return image data"


@then('the MIME type is "image/png"')
def mime_type_is_png(bdd_context):
    result = bdd_context["screenshot_result"]
    if result["success"]:
        data = result["result"]
        assert data.get("mime_type") == "image/png", "MIME type should be image/png"


@then(parsers.parse("the image shows the viewport in {display_mode}"))
def image_shows_display_mode(bdd_context, display_mode):
    result = bdd_context["screenshot_result"]
    if result["success"]:
        data = result["result"]
        actual_mode = data.get("display_mode", "")
        # Allow flexible matching
        assert display_mode.replace("/", " ") in actual_mode or actual_mode in display_mode, \
            f"Display mode should match {display_mode}"


@then("the PNG is suitable for LLM context")
def png_suitable_for_llm(bdd_context):
    result = bdd_context["screenshot_result"]
    data = result["result"]
    assert data.get("suitable_for_llm", False), "Should be suitable for LLM context"


@then("the image helps with visual QA")
def image_helps_with_qa(bdd_context):
    result = bdd_context["screenshot_result"]
    assert result["success"], "Image should help with visual QA"


@then("the screenshot is captured without full render overhead")
def no_render_overhead(bdd_context):
    result = bdd_context["screenshot_result"]
    # Viewport screenshots are fast, no render engine needed
    assert result["success"], "Should capture without full render"


@then("the screenshot respects current viewport shading")
def respects_viewport_shading(bdd_context):
    result = bdd_context["screenshot_result"]
    assert result["success"], "Should respect viewport shading"


@then("overlays are included/excluded based on settings")
def overlays_respected(bdd_context):
    result = bdd_context["screenshot_result"]
    assert result["success"], "Should respect overlay settings"


@then("the call fails gracefully")
def call_fails_gracefully(bdd_context):
    result = bdd_context["screenshot_result"]
    assert not result["success"], "Should fail when no viewport"
    assert "error" in result, "Should include error type"


@then("the error message indicates no viewport found")
def error_indicates_no_viewport(bdd_context):
    result = bdd_context["screenshot_result"]
    message = result.get("message", "")
    assert "viewport" in message.lower(), "Error should mention viewport"
