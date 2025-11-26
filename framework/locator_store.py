import json
import os
import difflib
from typing import Dict, Any
from framework.config import config

class LocatorStore:
    def __init__(self, pages_dir: str = "pages"):
        self.pages_dir = pages_dir
        self._locators = self._load_locators()
        self.healing_config = config.get("healing", {})

    def _load_locators(self) -> Dict[str, Any]:
        locators = {}
        for filename in os.listdir(self.pages_dir):
            if filename.endswith(".json"):
                page_name = os.path.splitext(filename)[0]
                filepath = os.path.join(self.pages_dir, filename)
                with open(filepath, "r") as f:
                    locators[page_name] = json.load(f)
        return locators

    def get_locator(self, page_name: str, locator_key: str) -> str:
        try:
            return self._locators[page_name][locator_key]["selector"]
        except KeyError:
            raise ValueError(f"Locator '{locator_key}' not found on page '{page_name}'")

    def update_locator(self, page_name: str, locator_key: str, new_selector: str, metadata: Dict[str, Any]):
        if page_name not in self._locators or locator_key not in self._locators[page_name]:
            raise ValueError(f"Locator '{locator_key}' not found on page '{page_name}' for update")

        original_locator = self._locators[page_name][locator_key]
        if "history" not in original_locator:
            original_locator["history"] = []

        original_locator["history"].append({
            "selector": original_locator["selector"],
            "deprecated_at": metadata["timestamp"],
            "test_name": metadata["test_name"],
            "url": metadata["url"]
        })

        original_locator["selector"] = new_selector
        original_locator["last_healed"] = metadata["timestamp"]

        if self.healing_config.get("auto_update_locators", False):
            self._save_locators(page_name)
        else:
            self._generate_patch(page_name)

    def _save_locators(self, page_name: str):
        filepath = os.path.join(self.pages_dir, f"{page_name}.json")
        with open(filepath, "w") as f:
            json.dump(self._locators[page_name], f, indent=4)

    def _generate_patch(self, page_name: str):
        filepath = os.path.join(self.pages_dir, f"{page_name}.json")

        with open(filepath, "r") as f:
            original_content = f.read()

        new_content = json.dumps(self._locators[page_name], indent=4)

        patch_dir = "reports/heal-audit"
        os.makedirs(patch_dir, exist_ok=True)
        patch_file = os.path.join(patch_dir, f"{page_name}.patch")

        diff = difflib.unified_diff(
            original_content.splitlines(keepends=True),
            new_content.splitlines(keepends=True),
            fromfile=filepath,
            tofile=filepath,
        )

        with open(patch_file, "w") as f:
            f.writelines(diff)

locator_store = LocatorStore()
