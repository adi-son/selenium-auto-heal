from framework.base_page import BasePage
import os

class LoginPage(BasePage):
    page_name = "login_page"

    def open_login_page(self):
        self.open(self.get_base_url())

    def login(self, username, password):
        self.safe_type(self.page_name, "username_field", username)
        self.safe_type(self.page_name, "password_field", password)
        self.safe_click(self.page_name, "login_button")

    def get_error_message(self):
        return self.safe_get_text(self.page_name, "error_message")
