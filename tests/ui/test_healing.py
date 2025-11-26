import pytest
from pages.login_page import LoginPage
from framework.locator_store import LocatorStore
import json
import shutil
from pathlib import Path

@pytest.mark.ui
class TestHealing(LoginPage):
    def test_healing_login_button(self):
        tmp_path = Path("tests/tmp")
        tmp_path.mkdir(exist_ok=True)

        original_file = Path("pages/login_page.json")
        temp_file = tmp_path / "login_page.json"
        shutil.copy(original_file, temp_file)

        temp_store = LocatorStore(pages_dir=str(tmp_path))
        self.locator_store = temp_store

        try:
            # Intentionally break the locator before the test runs
            original_selector = self.locator_store.get_locator("login_page", "login_button")
            self.locator_store._locators["login_page"]["login_button"]["selector"] = "#login-button-broken"

            self.open_login_page()
            self.login("standard_user", "secret_sauce")
            self.assert_element("div.inventory_list")

            # Verify that the locator was healed in the locator store
            healed_selector = self.locator_store.get_locator("login_page", "login_button")
            assert healed_selector == original_selector
        finally:
            shutil.rmtree(tmp_path)
