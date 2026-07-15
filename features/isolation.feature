Feature: Isolation support payment
  As someone self-isolating
  I want to apply for financial support
  So that I can afford to stay home

  Background:
    Given a user "isolating_user" exists with password "testtrace123"
    And I am signed in as "isolating_user"

  Scenario: View isolation status
    When I visit the isolation page
    Then I should see "Isolation history"
