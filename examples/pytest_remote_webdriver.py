"""Example pytest test using the remote Selenium hub.

Run:
    SELENIUM_REMOTE_URL=http://10.0.0.20:4444/wd/hub \
        pytest examples/pytest_remote_webdriver.py -q
"""

import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless=new")
    drv = webdriver.Remote(
        command_executor=os.environ["SELENIUM_REMOTE_URL"],
        options=options,
    )
    yield drv
    drv.quit()


def test_homepage_loads(driver):
    driver.get("https://example.com")
    assert "Example Domain" in driver.title
