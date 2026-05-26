Feature: Listing stored currency rates
  As a user of the application
  I want to query the stored exchange rates
  So that I can review them grouped by year, quarter, month, or day

  Background:
    Given the database has rates for USD on 2024-01-02, 2024-01-15 and 2024-02-10

  Scenario: Listing distinct currency codes
    When I GET /api/currencies/
    Then the response status should be 200
    And the response should contain the currency code "USD"

  Scenario: Listing rates for a given day
    When I GET /api/currencies/2024-01-02/
    Then the response status should be 200
    And the response should list 1 record

  Scenario Outline: Aggregating rates by a calendar period
    When I GET /api/currencies/grouped/?period=<period>&code=USD
    Then the response status should be 200
    And the response should list <count> grouped records

    Examples:
      | period  | count |
      | year    | 1     |
      | quarter | 1     |
      | month   | 2     |
      | day     | 3     |
