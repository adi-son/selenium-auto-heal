import pytest
from pages.login_page import LoginPage
import os

@pytest.mark.ui
class TestLogin(LoginPage):
    def test_successful_login(self):
        self.open_login_page()
        self.login("standard_user", "secret_sauce")
        self.assert_element("div.inventory_list")

    def test_failed_login(self):
        self.open_login_page()
        self.login("locked_out_user", "secret_sauce")
        error_message = self.get_error_message()
        self.assert_in("Epic sadface: Sorry, this user has been locked out.", error_message)
