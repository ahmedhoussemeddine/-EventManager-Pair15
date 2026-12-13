import os
from urllib.error import URLError
from urllib.request import urlopen

import pytest

selenium = pytest.importorskip("selenium")
from selenium import webdriver  # noqa: E402
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException  # noqa: E402
from selenium.webdriver.common.by import By  # noqa: E402
from selenium.webdriver.support import expected_conditions as EC  # noqa: E402
from selenium.webdriver.support.ui import WebDriverWait  # noqa: E402


BASE_URL = os.getenv("E2E_BASE_URL", "http://localhost").rstrip("/")


def _is_frontend_reachable() -> bool:
    try:
        with urlopen(f"{BASE_URL}/index.html", timeout=2) as response:
            return response.status == 200
    except (URLError, TimeoutError, OSError):
        return False


@pytest.fixture
def driver():
    if not _is_frontend_reachable() and os.getenv("RUN_E2E") != "1":
        pytest.skip(f"Live frontend not reachable at {BASE_URL} (set RUN_E2E=1 to force).")

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    browser = webdriver.Chrome(options=options)
    try:
        yield browser
    finally:
        browser.quit()


@pytest.mark.e2e
def test_index_page_loads(driver):
    driver.get(f"{BASE_URL}/index.html")
    assert "Event Manager" in driver.title
    assert "Active Events" in driver.page_source


@pytest.mark.e2e
def test_create_event_workflow(driver):
    driver.get(f"{BASE_URL}/create-event.html")
    driver.find_element(By.ID, "title").send_keys("DevOps Summit 2026")
    driver.find_element(By.ID, "location").send_keys("Constantine")
    driver.find_element(By.ID, "capacity").send_keys("150")
    driver.find_element(By.ID, "submit-btn").click()

    WebDriverWait(
        driver,
        10,
        ignored_exceptions=(StaleElementReferenceException, NoSuchElementException),
    ).until(lambda d: "event-details" in d.current_url)
    assert "event-details" in driver.current_url
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "event-title"), "DevOps Summit 2026")
    )
