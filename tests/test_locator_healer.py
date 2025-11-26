import pytest
from bs4 import BeautifulSoup
from framework.healing_strategies import fuzzy_match_strategy, css_selector_fallback_strategy

def test_fuzzy_match_strategy_id():
    dom = """
    <html>
        <body>
            <input id="user-name" name="username" />
            <input id="password" name="password" />
        </body>
    </html>
    """
    soup = BeautifulSoup(dom, "lxml")
    context = {"text": ""}
    candidates = fuzzy_match_strategy.fuzzy_match_attributes(soup, "#user-name", context)
    assert len(candidates) > 0
    assert any(c["selector"] == "#user-name" for c in candidates)

def test_css_selector_fallback_strategy():
    dom = """
    <html>
        <body>
            <div class="login-box">
                <button class="btn primary">Login</button>
            </div>
        </body>
    </html>
    """
    soup = BeautifulSoup(dom, "lxml")
    context = {}
    candidates = css_selector_fallback_strategy.css_selector_fallback(soup, ".login-button", context)
    assert len(candidates) > 0
    assert any(c["selector"] == "button.btn.primary" for c in candidates)
