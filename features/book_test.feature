Feature: Book a COVID-19 test
  As a user
  I want to book a test
  So that I can find out if I have COVID-19

  Background:
    Given a user "test_patient" exists with password "testtrace123"
    And a test site "London Excel Drive-through" exists
    And I am signed in as "test_patient"

  Scenario: View book test page
    When I visit the book test page
    Then I should see "Book a COVID-19 test"

  Scenario: Book a PCR test
    When I book a PCR test at "London Excel Drive-through"
    Then I should have a test booking
