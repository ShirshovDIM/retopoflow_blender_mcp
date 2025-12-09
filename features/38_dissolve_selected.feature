Feature: Dissolve Selected Elements
  As a retopology agent
  I need to dissolve selected mesh elements
  So that I can simplify topology without creating holes

  Background:
    Given Blender is running with MCP addon connected
    And a mesh object "Cube" exists in the scene
    And "Cube" is in Edit Mode

  Scenario: Dissolve selected vertices
    Given selection mode is VERT
    And vertices at indices [0, 1] are selected
    When I call dissolve_selected with mode "VERT"
    Then the result should indicate success
    And the mesh should have fewer vertices

  Scenario: Dissolve selected edges
    Given selection mode is EDGE
    And edges at indices [0, 2] are selected
    When I call dissolve_selected with mode "EDGE"
    Then the result should indicate success
    And the mesh should have fewer edges

  Scenario: Dissolve selected faces
    Given selection mode is FACE
    And faces at indices [0, 1] are selected
    When I call dissolve_selected with mode "FACE"
    Then the result should indicate success
    And the mesh should have fewer faces

  Scenario: Dissolve with use_verts option
    Given selection mode is EDGE
    And edges at indices [0] are selected
    When I call dissolve_selected with mode "EDGE" and use_verts True
    Then the result should indicate success
    And connected vertices should also be dissolved

  Scenario: No selection returns error
    Given no elements are selected
    When I call dissolve_selected with mode "VERT"
    Then the result should contain an error message
