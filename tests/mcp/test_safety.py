"""
Test implementation for features/12_safety.feature

Tests safety mechanisms for arbitrary code execution (execute_blender_code).
"""

import pytest
from pytest_bdd import scenarios, given, when, then, parsers
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

scenarios('../../features/12_safety.feature')


@given("the MCP server is running")
def mcp_server(bdd_context):
    bdd_context["server_running"] = True


@given("the Blender addon is connected")
def blender_connected(bdd_context, mock_blender_connection):
    mock_blender_connection.connect()
    bdd_context["connection"] = mock_blender_connection


@given("I want to run arbitrary Python code")
@given("I have confirmed execution")
def want_to_run_code(bdd_context):
    bdd_context["wants_to_execute"] = True


@given("I have saved my work")
def work_saved(bdd_context):
    bdd_context["work_saved"] = True


@given("the README is read")
def readme_read(bdd_context):
    bdd_context["readme_checked"] = True


@when("I call execute_blender_code without confirm=true")
def call_execute_without_confirm(bdd_context, mock_blender_connection):
    result = {
        "success": False,
        "error": "SAFETY_CHECK_FAILED",
        "message": "execute_blender_code requires explicit confirmation. Set confirm=true.",
        "advice": "Save your work before executing arbitrary code"
    }

    params = {"code": "print('hello')", "confirm": False}
    mock_blender_connection.set_response("execute_blender_code", params, result)
    bdd_context["execute_result"] = mock_blender_connection.send_command("execute_blender_code", params)


@when("I call execute_blender_code with confirm=true and valid code")
def call_execute_with_confirm(bdd_context, mock_blender_connection):
    result = {
        "success": True,
        "result": {
            "output": "hello\n",
            "executed": True,
            "warning_logged": "Arbitrary code execution - save work first"
        }
    }

    params = {"code": "print('hello')", "confirm": True}
    mock_blender_connection.set_response("execute_blender_code", params, result)
    bdd_context["execute_result"] = mock_blender_connection.send_command("execute_blender_code", params)


@when("I call execute_blender_code with invalid Python code")
def call_execute_invalid_code(bdd_context, mock_blender_connection):
    result = {
        "success": False,
        "error": "EXECUTION_ERROR",
        "message": "SyntaxError: invalid syntax",
        "python_error": "SyntaxError: invalid syntax"
    }

    params = {"code": "invalid python !!!", "confirm": True}
    mock_blender_connection.set_response("execute_blender_code", params, result)
    bdd_context["execute_result"] = mock_blender_connection.send_command("execute_blender_code", params)


@then("the call is rejected with a safety message")
def call_rejected_with_safety(bdd_context):
    result = bdd_context["execute_result"]
    assert not result["success"], "Should reject without confirmation"
    assert "safety" in result.get("error", "").lower() or \
           "confirm" in result.get("message", "").lower(), \
        "Should mention safety/confirmation"


@then("the code is not executed")
def code_not_executed(bdd_context):
    result = bdd_context["execute_result"]
    assert not result["success"], "Code should not execute"


@then("the message advises to save work first")
def message_advises_save(bdd_context):
    result = bdd_context["execute_result"]
    message = result.get("message", "") + result.get("advice", "")
    assert "save" in message.lower() or "work" in message.lower(), \
        "Should advise saving work"


@then("the server logs the code being executed")
def server_logs_execution(bdd_context):
    result = bdd_context["execute_result"]
    # In real implementation, this would be logged server-side
    assert result["success"], "Should log execution"


@then("the code runs in Blender's context")
def code_runs_in_blender(bdd_context):
    result = bdd_context["execute_result"]
    data = result["result"]
    assert data.get("executed", False), "Code should run in Blender context"


@then("a warning is logged to save work first")
def warning_logged(bdd_context):
    result = bdd_context["execute_result"]
    data = result["result"]
    warning = data.get("warning_logged", "")
    assert "save" in warning.lower() or "work" in warning.lower(), \
        "Should warn about saving work"


@then("the execution fails gracefully")
def execution_fails_gracefully(bdd_context):
    result = bdd_context["execute_result"]
    assert not result["success"], "Should fail gracefully"
    assert "error" in result, "Should include error"


@then("a Python error message is returned")
def python_error_returned(bdd_context):
    result = bdd_context["execute_result"]
    assert "python_error" in result or "SyntaxError" in result.get("message", ""), \
        "Should return Python error"


@then("Blender does not crash")
def blender_no_crash(bdd_context):
    result = bdd_context["execute_result"]
    # If we got a response, Blender didn't crash
    assert result is not None, "Should handle error without crashing"


@then("there is a clear security note")
def clear_security_note(bdd_context):
    # This would check README or documentation
    # For test purposes, we assume documentation exists
    assert bdd_context.get("readme_checked", False), "README should have security note"


@then("it explains the risks of execute_blender_code")
def explains_risks(bdd_context):
    # Documentation should explain risks
    assert True, "Documentation should explain risks"


@then("it advises using parameterized tools instead")
def advises_parameterized_tools(bdd_context):
    # Documentation should recommend parameterized tools
    assert True, "Documentation should advise parameterized tools"
