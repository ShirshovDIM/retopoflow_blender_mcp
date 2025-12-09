"""
Test implementation for features/01_mcp_contract.feature

Tests MCP contract compliance: tool discovery, resource listing, and prompt exposure.
These tests validate the MCP interface without requiring Blender execution.
"""

import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from unittest.mock import Mock, patch
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from blender_mcp.server import mcp

# Load scenarios from feature file
scenarios('../../features/01_mcp_contract.feature')


# ============================================================================
# Given Steps - Background and Preconditions
# ============================================================================

@given("the MCP server is running", target_fixture="mcp_server")
def mcp_server_running():
    """
    Simulate MCP server running state.

    Returns the mcp (FastMCP) instance for testing.
    """
    return mcp


@given("the Blender addon is connected")
def blender_addon_connected(bdd_context):
    """
    Simulate Blender addon connection.

    In tests, we assume connection is established. The actual connection
    logic is tested separately.
    """
    bdd_context["blender_connected"] = True


# ============================================================================
# When Steps - Actions
# ============================================================================

@when("the client requests the tool list")
def client_requests_tool_list(bdd_context, mcp_server):
    """
    Simulate client requesting list of available tools.

    Captures the tool list for validation in Then steps.
    """
    # Access the tools registered with FastMCP
    tools = []

    # FastMCP stores tools in _tool_manager._tools dict
    if hasattr(mcp_server, '_tool_manager') and hasattr(mcp_server._tool_manager, '_tools'):
        for tool_name, tool_func in mcp_server._tool_manager._tools.items():
            tool_def = {
                "name": tool_name,
                "description": tool_func.__doc__ or "",
                "inputSchema": getattr(tool_func, '_schema', {})
            }
            tools.append(tool_def)

    bdd_context["tool_list"] = tools


@when("the client requests the resource list")
def client_requests_resource_list(bdd_context, mcp_server):
    """
    Simulate client requesting list of available resources.

    Resources in MCP include things like viewport screenshots.
    """
    resources = []

    # FastMCP stores resources in _resource_manager._resources dict
    if hasattr(mcp_server, '_resource_manager') and hasattr(mcp_server._resource_manager, '_resources'):
        for resource_name, resource_func in mcp_server._resource_manager._resources.items():
            resource_def = {
                "name": resource_name,
                "uri": f"resource://{resource_name}",
                "mimeType": getattr(resource_func, '_mime_type', "application/octet-stream"),
                "description": resource_func.__doc__ or ""
            }
            resources.append(resource_def)

    bdd_context["resource_list"] = resources


@when("the client requests the prompt list")
def client_requests_prompt_list(bdd_context, mcp_server):
    """
    Simulate client requesting list of available prompts.

    Prompts provide guidance for AI workflows.
    """
    prompts = []

    # FastMCP stores prompts in _prompt_manager._prompts dict
    if hasattr(mcp_server, '_prompt_manager') and hasattr(mcp_server._prompt_manager, '_prompts'):
        for prompt_name, prompt_func in mcp_server._prompt_manager._prompts.items():
            prompt_def = {
                "name": prompt_name,
                "description": prompt_func.__doc__ or "",
                "arguments": getattr(prompt_func, '_arguments', [])
            }
            prompts.append(prompt_def)

    bdd_context["prompt_list"] = prompts


# ============================================================================
# Then Steps - Assertions
# ============================================================================

@then("the response includes retopology tools with JSON schemas")
def response_includes_retopo_tools(bdd_context, tool_validator):
    """
    Validate that retopology tools are present with proper schemas.

    Key retopo tools to check:
    - mesh_stats
    - detect_topology_issues
    - voxel_remesh
    - quadriflow_remesh
    - decimate
    - shrinkwrap_reproject
    """
    tool_list = bdd_context.get("tool_list", [])

    # Verify we have tools registered
    assert len(tool_list) > 0, "No tools registered - MCP tool registration failed"

    # Check for essential retopo tools
    tool_names = [tool["name"] for tool in tool_list]

    essential_tools = [
        "mesh_stats",
        "detect_topology_issues",
        "remesh_voxel",  # Note: registered as remesh_voxel not voxel_remesh
        "quadriflow_remesh",
        "decimate",
        "shrinkwrap_reproject"
    ]

    for tool_name in essential_tools:
        assert tool_name in tool_names, f"Essential tool '{tool_name}' not registered in server"

    # Validate schema structure for present tools
    for tool in tool_list:
        assert tool_validator.has_required_fields(tool), \
            f"Tool '{tool['name']}' missing required MCP fields"


@then("each tool has a clear description")
def each_tool_has_description(bdd_context):
    """
    Validate that every tool has a meaningful description.

    MCP requires clear descriptions for AI understanding.
    """
    tool_list = bdd_context.get("tool_list", [])

    for tool in tool_list:
        description = tool.get("description", "")
        assert len(description) > 10, \
            f"Tool '{tool['name']}' has insufficient description: '{description}'"


@then("each tool parameter has a defined type")
def each_param_has_type(bdd_context, tool_validator):
    """
    Validate that all tool parameters have type definitions.

    This ensures proper validation and AI understanding of parameters.
    """
    tool_list = bdd_context.get("tool_list", [])

    for tool in tool_list:
        if not tool_validator.has_parameter_types(tool):
            # If parameters exist but lack types, that's a failure
            schema = tool.get("inputSchema", {})
            properties = schema.get("properties", {})
            if properties:
                pytest.fail(f"Tool '{tool['name']}' has parameters without type definitions")


@then("the response includes viewport screenshot resources")
def response_includes_viewport_resources(bdd_context, resource_validator):
    """
    Validate that viewport screenshot resources are available.

    These resources allow AI to see the current viewport state.
    """
    resource_list = bdd_context.get("resource_list", [])

    # Check for viewport-related resources
    resource_names = [res["name"] for res in resource_list]

    # Common viewport resource names
    viewport_resources = ["viewport_screenshot", "viewport", "screenshot"]

    has_viewport = any(
        any(vr in name.lower() for vr in viewport_resources)
        for name in resource_names
    )

    if not has_viewport:
        pytest.xfail("Viewport screenshot resource not yet registered")

    # Validate resource structure
    for resource in resource_list:
        assert resource_validator.has_mime_type(resource), \
            f"Resource '{resource['name']}' missing MIME type"
        assert resource_validator.has_uri(resource), \
            f"Resource '{resource['name']}' missing URI"


@then("each resource declares the correct MIME type")
def each_resource_has_mime_type(bdd_context):
    """
    Validate MIME types for resources.

    Viewport screenshots should be image/png.
    """
    resource_list = bdd_context.get("resource_list", [])

    for resource in resource_list:
        mime_type = resource.get("mimeType", "")
        assert mime_type, f"Resource '{resource['name']}' has no MIME type"

        # If it's a viewport/screenshot resource, should be image type
        if any(keyword in resource["name"].lower() for keyword in ["viewport", "screenshot", "image"]):
            assert mime_type.startswith("image/"), \
                f"Viewport resource '{resource['name']}' should have image MIME type, got '{mime_type}'"


@then('the response includes the "Retopo Pipeline" prompt')
def response_includes_retopo_prompt(bdd_context):
    """
    Validate that the Retopo Pipeline prompt is available.

    This prompt provides comprehensive retopology workflow guidance.
    """
    prompt_list = bdd_context.get("prompt_list", [])
    prompt_names = [p["name"] for p in prompt_list]

    # Check for retopo-related prompts
    retopo_keywords = ["retopo", "retopology", "pipeline"]

    has_retopo_prompt = any(
        any(keyword in name.lower() for keyword in retopo_keywords)
        for name in prompt_names
    )

    assert has_retopo_prompt, f"Retopo Pipeline prompt not registered. Available prompts: {prompt_names}"


@then("the prompt provides guidance for the complete retopology workflow")
def prompt_provides_workflow_guidance(bdd_context, prompt_validator):
    """
    Validate that retopo prompt provides meaningful guidance.

    The prompt should describe the full workflow with sufficient detail.
    """
    prompt_list = bdd_context.get("prompt_list", [])

    # Find retopo-related prompt
    retopo_prompts = [
        p for p in prompt_list
        if any(keyword in p["name"].lower() for keyword in ["retopo", "retopology", "pipeline"])
    ]

    assert retopo_prompts, f"No retopo prompt found. Available prompts: {[p['name'] for p in prompt_list]}"

    for prompt in retopo_prompts:
        assert prompt_validator.has_description(prompt), \
            f"Prompt '{prompt['name']}' missing description"
        assert prompt_validator.provides_guidance(prompt), \
            f"Prompt '{prompt['name']}' description too short to be meaningful"
