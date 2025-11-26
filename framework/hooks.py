import pytest
import os
import json

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    extra = getattr(report, "extra", [])

    if report.when == "call" or report.when == "setup":
        # Add screenshot on failure
        if report.failed and "sb" in item.fixturenames:
            sb = item.funcargs["sb"]
            screenshot_dir = "reports/screenshots"
            os.makedirs(screenshot_dir, exist_ok=True)
            screenshot_path = os.path.join(screenshot_dir, f"{item.name}.png")
            sb.save_screenshot(screenshot_path)
            extra.append(pytest.html.extras.image(screenshot_path))

        # Add healing info
        heal_log_path = "reports/heal-audit/heal_audit.log"
        if os.path.exists(heal_log_path):
            with open(heal_log_path, "r") as f:
                for line in f:
                    try:
                        healing_data = json.loads(line)
                        if healing_data.get("test_name") == item.name:
                             extra.append(pytest.html.extras.text(f"Healing Action: {healing_data}", name="Healing Info"))
                    except json.JSONDecodeError:
                        continue

    report.extra = extra
