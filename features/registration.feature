Feature: User registration and login
  As a member of the public
  I want to register and sign in
  So that I can use Test and Trace services

  Scenario: Register a new account
    Given I am on the registration page
    When I register with username "new_user" and password "securepass123"
    Then I should be redirected to the home page

  Scenario: Sign in with existing account
    Given a user "jane_doe" exists with password "testtrace123"
    When I sign in as "jane_doe" with password "testtrace123"
    Then I should see the home page
