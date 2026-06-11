@HU-RC-OTP-001 @omnichannel @transcript-pdf
Feature: Request an omnichannel PDF transcript
  As an authorized omnichannel agent
  I want to request the PDF transcript of a closed conversation
  So that the conversation can be retained as auditable evidence

  @E2E-OTP-01
  Scenario: Reject a request without authentication
    Given the requester is not authenticated
    When the requester asks for a PDF transcript
    Then the API responds with status 401

  @E2E-OTP-02
  Scenario: Reject a requester without permission
    Given an authenticated user without the request-pdf-transcript permission
    When the user asks for a PDF transcript
    Then the API responds with status 403

  @E2E-OTP-03
  Scenario: Reject an unknown room
    Given an authenticated administrator
    And the requested room does not exist
    When the administrator asks for a PDF transcript
    Then the API responds with status 400

  @E2E-OTP-04
  Scenario: Reject an open omnichannel room
    Given an open omnichannel room
    When the administrator asks for its PDF transcript
    Then the API responds with status 400

  @E2E-OTP-05
  Scenario: Generate a PDF transcript for a closed served room
    Given a closed omnichannel room that was served by an agent
    When the agent asks for its PDF transcript
    Then the API responds with status 200
    And the room receives a pdfTranscriptFileId

  @E2E-OTP-06
  Scenario: Accept an idempotent request when the transcript exists
    Given a room with an existing PDF transcript
    When the agent asks for the PDF transcript again
    Then the API responds with status 200
    And no duplicate transcript is generated
