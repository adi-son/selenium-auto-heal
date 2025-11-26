import os
import re
import time
from typing import List, Dict, Any, Tuple, Optional
from bs4 import BeautifulSoup
from framework.config import config
from framework.utils.logger import get_logger
from framework.healing_strategies import fuzzy_match_strategy, css_selector_fallback_strategy

logger = get_logger(__name__)

class LocatorHealer:
    def __init__(self, healing_config: Dict[str, Any]):
        self.config = healing_config
        self.strategies = [
            fuzzy_match_strategy.fuzzy_match_attributes,
            css_selector_fallback_strategy.css_selector_fallback,
        ]

    def attempt_heal(self, driver, original_selector: str, context: Dict[str, Any]) -> Tuple[Optional[str], float, Dict[str, Any]]:
        if not self.config.get("enabled", False):
            return None, 0.0, {}

        logger.info(f"Attempting to heal locator: {original_selector}")

        dom = driver.page_source
        screenshot_path = self._save_screenshot(driver, context)

        soup = BeautifulSoup(dom, "lxml")
        candidates = []

        for strategy in self.strategies:
            candidates.extend(strategy(soup, original_selector, context))

        if not candidates:
            logger.warning("No healing candidates found.")
            return None, 0.0, {"screenshot": screenshot_path, "dom": dom}

        ranked_candidates = self._rank_candidates(candidates)
        best_candidate = ranked_candidates[0]

        confidence = best_candidate["score"]
        if confidence >= self.config.get("confidence_threshold", 0.8):
            logger.info(f"High confidence candidate found: {best_candidate['selector']} (Score: {confidence:.2f})")
            metadata = {
                "healed_selector": best_candidate["selector"],
                "confidence": confidence,
                "screenshot": screenshot_path,
                "dom": dom,
                "strategy": best_candidate["strategy"],
            }
            return best_candidate["selector"], confidence, metadata
        else:
            logger.warning(f"No candidate met the confidence threshold of {self.config.get('confidence_threshold', 0.8)}. Best score: {confidence:.2f}")
            return None, 0.0, {"screenshot": screenshot_path, "dom": dom, "candidates": ranked_candidates}

    def _rank_candidates(self, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return sorted(candidates, key=lambda x: x["score"], reverse=True)

    def _save_screenshot(self, driver, context: Dict[str, Any]) -> str:
        reports_dir = os.path.join("reports", "healing")
        os.makedirs(reports_dir, exist_ok=True)
        filename = f"{context['test_name']}_{context['page_name']}_{context['locator_key']}_{int(time.time())}.png"
        filepath = os.path.join(reports_dir, filename)
        driver.save_screenshot(filepath)
        return filepath

locator_healer = LocatorHealer(config.get("healing", {}))
