# Design Documentation

This document provides an overview of the framework's design, with a focus on the locator auto-healing system.

## Architecture

The framework is designed to be modular and extensible. The key components are:

*   **`framework/`:** Contains the core components of the framework, including the `BasePage`, `LocatorStore`, `LocatorHealer`, and `ApiClient`.
*   **`pages/`:** Contains the Page Object Models (POMs), with locators stored in JSON files.
*   **`tests/`:** Contains the UI and API tests, separated into subdirectories.
*   **`config.yaml`:** The main configuration file for the framework.

## Locator Auto-Heal Algorithm

The locator auto-healing mechanism is designed to automatically correct broken locators during test execution. When an action fails because a locator cannot be found, the framework performs the following steps:

1.  **Capture Diagnostics:** The current DOM and a screenshot are captured for analysis.

2.  **Candidate Search:** The framework searches the DOM for candidate replacement locators using a variety of strategies:
    *   **Fuzzy Attribute Matching:** Fuzzy matching is used on element attributes like `id`, `name`, `aria-label`, and `class`.
    *   **CSS Selector Fallback:** A fallback strategy generates CSS selectors based on element tags and classes.

3.  **Candidate Ranking:** The candidates are ranked based on a confidence score, which is calculated using a combination of factors, including the similarity of attributes and text.

4.  **Healing and Retry:** If a candidate with a confidence score above a configurable threshold is found, the following actions are taken:
    *   The canonical locator store (`.json` file) is updated with the new selector.
    *   The original action is retried with the new locator.

5.  **Failure:** If no high-confidence candidate is found, the test fails, and the diagnostic information is included in the test report.
