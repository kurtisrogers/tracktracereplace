Feature: Venue check-in
  As a venue visitor
  I want to check in using a QR code
  So that I can be notified of exposures

  Background:
    Given a user "venue_user" exists with password "testtrace123"
    And a venue "The Crown Pub" exists owned by "venue_user"
    And I am signed in as "venue_user"

  Scenario: Check in to a venue
    When I check in to "The Crown Pub"
    Then I should have a venue check-in record
