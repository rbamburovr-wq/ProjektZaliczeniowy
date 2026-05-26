Feature: Fetching currency exchange rates from NBP
  As a user of the application
  I want to fetch currency rates from the NBP API
  So that they are persisted in the local database for browsing

  Scenario: Successfully fetching rates for a single day
    Given the NBP API will return USD and EUR rates for 2024-01-02
    When I POST to /api/currencies/fetch/ for 2024-01-02 to 2024-01-02
    Then the response status should be 201
    And the database should contain 2 exchange rate records
    And one of them should have code "USD"

  Scenario: Fetching the same day twice does not duplicate records
    Given the NBP API will return USD and EUR rates for 2024-01-02
    When I POST to /api/currencies/fetch/ for 2024-01-02 to 2024-01-02
    And I POST to /api/currencies/fetch/ for 2024-01-02 to 2024-01-02
    Then the database should contain 2 exchange rate records
