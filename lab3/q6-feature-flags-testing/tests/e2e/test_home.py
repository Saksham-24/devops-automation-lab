"""Selenium headless Chrome end-to-end tests for the demo application."""

import json
import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

BASE_URL = os.getenv("APP_BASE_URL", "http://localhost:8080")


@pytest.fixture(scope="module")
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


def test_health_endpoint(driver):
    driver.get(f"{BASE_URL}/health")
    body = driver.find_element(By.TAG_NAME, "body").text
    payload = json.loads(body)
    assert payload["status"] == "UP"


def test_feature_flag_response(driver):
    driver.get(f"{BASE_URL}/")
    body = driver.find_element(By.TAG_NAME, "body").text
    payload = json.loads(body)
    expected_v2 = os.getenv("FEATURE_GREETING_V2", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    assert payload["feature_greeting_v2"] is expected_v2
    if expected_v2:
        assert "v2" in payload["greeting"].lower()
    else:
        assert "v1" in payload["greeting"].lower()
