Feature: Positive test triggers contact tracing
  As the system
  I want to automatically open trace cases
  So that close contacts can be notified

  Background:
    Given a user "index_case" exists with password "testtrace123"
    And a test site "Test Centre" exists
    And I am signed in as "index_case"

  Scenario: Report a positive test result
    Given I have a booked PCR test
    When I report a positive test result
    Then a contact trace case should be opened
    And an isolation period should be created
