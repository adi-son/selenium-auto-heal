# SeleniumBase+Pytest Automation Framework

This is a comprehensive test automation framework built with SeleniumBase and pytest. It supports UI and API testing, and features a robust locator auto-heal system.

## Features

*   **SeleniumBase:** For browser control and UI utilities.
*   **Pytest:** As the test runner and test discovery engine.
*   **Page Object Model (POM):** For a clear and maintainable test structure.
*   **API Testing Layer:** A simple `requests`-based client for API tests.
*   **Locator Auto-Healing:** Automatically heals broken locators and updates the locator store.
*   **CI-Ready:** Includes a GitHub Actions workflow for continuous integration.
*   **Rich Reporting:** Integrates with `pytest-html` for detailed test reports.

## Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-name>
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Running Tests

*   **Run all tests:**
    ```bash
    pytest
    ```

*   **Run only UI tests:**
    ```bash
    pytest -m ui
    ```

*   **Run only API tests:**
    ```bash
    pytest -m api
    ```

*   **Run a specific test file:**
    ```bash
    pytest tests/ui/test_login.py
    ```

After the tests have run, a `report.html` file will be generated in the `reports/` directory.
