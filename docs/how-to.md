# How-To Guide for Contributors

This guide provides instructions for common tasks, such as adding new pages, locators, and tests.

## Adding a New Page

1.  **Create a JSON locator file:** In the `pages/` directory, create a new `.json` file for your page (e.g., `inventory_page.json`). Add your locators to this file in the following format:

    ```json
    {
        "inventory_item": {
            "selector": ".inventory_item",
            "description": "An item in the inventory"
        }
    }
    ```

2.  **Create a page object class:** In the `pages/` directory, create a new `.py` file for your page object (e.g., `inventory_page.py`). The class should inherit from `BasePage` and define methods for interacting with the page.

    ```python
    from framework.base_page import BasePage

    class InventoryPage(BasePage):
        page_name = "inventory_page"

        def get_item_count(self):
            return len(self.find_elements(self.get_locator(self.page_name, "inventory_item")))
    ```

## Adding a New Test

1.  **Create a new test file:** In the appropriate subdirectory of `tests/` (e.g., `tests/ui/`), create a new test file (e.g., `test_inventory.py`).

2.  **Write your test:** The test class should inherit from the appropriate page object and use the methods defined in the page object to interact with the page.

    ```python
    import pytest
    from pages.inventory_page import InventoryPage

    @pytest.mark.ui
    class TestInventory(InventoryPage):
        def test_inventory_item_count(self):
            # Assumes the user is already logged in
            self.open_url("https://www.saucedemo.com/inventory.html")
            assert self.get_item_count() > 0
    ```
