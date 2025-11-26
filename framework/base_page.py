from seleniumbase import BaseCase
from selenium.common.exceptions import TimeoutException
from seleniumbase.common.exceptions import NoSuchElementException
from framework.locator_store import locator_store
from framework.locator_healer import locator_healer
from framework.utils.logger import get_logger
from framework.config import config
import time
import inspect
import os
import json
from typing import Callable, Any

logger = get_logger(__name__)

class BasePage(BaseCase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.locator_store = locator_store
        self.healer = locator_healer
        self.healing_config = config.get("healing", {})

    def get_locator(self, page_name: str, locator_key: str) -> str:
        return self.locator_store.get_locator(page_name, locator_key)

    def get_base_url(self) -> str:
        return config.get("base_url", "")

    def _safe_action(self, action: Callable[..., Any], page_name: str, locator_key: str, *args, **kwargs):
        locator = self.get_locator(page_name, locator_key)
        for attempt in range(self.healing_config.get("retry_count", 1) + 1):
            try:
                return action(locator, *args, **kwargs)
            except (NoSuchElementException, TimeoutException):
                if attempt < self.healing_config.get("retry_count", 1):
                    new_locator = self._attempt_heal(page_name, locator_key)
                    if new_locator:
                        locator = new_locator
                    else:
                        break
        raise NoSuchElementException(f"Could not perform action on element {locator_key} on page {page_name} after healing attempts.")

    def safe_click(self, page_name: str, locator_key: str, timeout: int = 10):
        self._safe_action(self.click, page_name, locator_key, timeout=timeout)

    def safe_type(self, page_name: str, locator_key: str, text: str, timeout: int = 10):
        self._safe_action(self.type, page_name, locator_key, text, timeout=timeout)

    def safe_get_text(self, page_name: str, locator_key: str, timeout: int = 10) -> str:
        return self._safe_action(self.get_text, page_name, locator_key, timeout=timeout)

    def _attempt_heal(self, page_name: str, locator_key: str):
        original_locator = self.get_locator(page_name, locator_key)

        test_name = "unknown_test"
        for frame in inspect.stack():
            if frame.function.startswith("test_"):
                test_name = frame.function
                break

        context = {
            "page_name": page_name,
            "locator_key": locator_key,
            "test_name": test_name,
            "url": self.get_current_url(),
            "timestamp": int(time.time()),
        }

        new_locator, confidence, metadata = self.healer.attempt_heal(self.driver, original_locator, context)

        if new_locator:
            self.locator_store.update_locator(page_name, locator_key, new_locator, {**context, **metadata})
            self._log_healing_action(page_name, locator_key, original_locator, new_locator, confidence, metadata)
            return new_locator

        return None

    def _log_healing_action(self, page_name: str, locator_key: str, old_selector: str, new_selector: str, confidence: float, metadata: dict):
        log_dir = "reports/heal-audit"
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, "heal_audit.log")

        log_entry = {
            "timestamp": metadata.get("timestamp", int(time.time())),
            "test_name": metadata.get("test_name", "unknown_test"),
            "page_name": page_name,
            "locator_key": locator_key,
            "original_selector": old_selector,
            "healed_selector": new_selector,
            "confidence": confidence,
            "strategy": metadata.get("strategy", "unknown"),
            "url": metadata.get("url", "unknown_url"),
            "screenshot": metadata.get("screenshot", "no_screenshot")
        }

        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
