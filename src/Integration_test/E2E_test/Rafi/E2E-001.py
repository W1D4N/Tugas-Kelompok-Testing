import os
import time
import pytest
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://anilist.co"
USERNAME = os.getenv("ANILIST_USERNAME", "nwh")
ANIME_ID = "1535"  # Death Note
ANIME_URL = f"{BASE_URL}/anime/{ANIME_ID}"
HOME_URL = f"{BASE_URL}/home"

CHROME_BINARY = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
USER_DATA_DIR = r"C:\selenium-profile"


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.binary_location = CHROME_BINARY
    options.add_argument(f"--user-data-dir={USER_DATA_DIR}")
    options.add_argument("--start-maximized")

    drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


def wait_clickable(driver, by, locator, timeout=15):
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, locator))
    )


def wait_presence(driver, by, locator, timeout=15):
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((by, locator))
    )


def find_visible_input(driver, selectors, timeout=10):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        for by, loc in selectors:
            for el in driver.find_elements(by, loc):
                if el.is_displayed() and el.is_enabled():
                    return el
        time.sleep(0.3)
    return None


def dump_debug_state(driver):
    try:
        driver.save_screenshot("debug_e2e_001.png")
    except Exception:
        pass
    try:
        with open("debug_list_html.txt", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
    except Exception:
        pass


def open_list_dropdown_and_select_watching(driver, timeout=15):
    arrow = wait_clickable(
        driver,
        By.CSS_SELECTOR,
        "div.list .el-dropdown-link, div.list .el-icon-arrow-down",
        timeout=timeout,
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", arrow)
    time.sleep(0.3)

    # Coba hover dulu, lalu klik kalau menu belum terbuka
    try:
        ActionChains(driver).move_to_element(arrow).perform()
        time.sleep(0.4)
    except Exception:
        pass

    menus = driver.find_elements(By.CSS_SELECTOR, "ul.el-dropdown-menu")
    if not any(m.is_displayed() for m in menus):
        arrow.click()
        time.sleep(0.5)

    end = time.monotonic() + timeout
    while time.monotonic() < end:
        items = driver.find_elements(
            By.XPATH,
            "//ul[contains(@class,'el-dropdown-menu')]//li[contains(@class,'el-dropdown-menu__item') and contains(normalize-space(),'Watching')]",
        )
        for item in items:
            try:
                if item.is_displayed() and item.is_enabled():
                    driver.execute_script(
                        "arguments[0].scrollIntoView({block: 'center'});", item
                    )
                    item.click()
                    return
            except Exception:
                continue
        time.sleep(0.3)

    dump_debug_state(driver)
    raise TimeoutException("Item 'Set as Watching' pada el-dropdown-menu tidak muncul/bisa diklik.")


def test_e2e_001_login_and_add_anime_to_list(driver):
    login_user = os.getenv("ANILIST_USER")
    login_pass = os.getenv("ANILIST_PASS")

    # 1-4. Login (pakai env var jika form terlihat, atau fallback ke sesi profil Chrome)
    driver.get(f"{BASE_URL}/login")
    time.sleep(1.5)

    if login_user and login_pass and "/login" in driver.current_url:
        user_input = find_visible_input(
            driver,
            [
                (By.CSS_SELECTOR, "input[type='email']"),
                (By.CSS_SELECTOR, "input[name='email']"),
                (By.CSS_SELECTOR, "input[autocomplete='username']"),
                (By.CSS_SELECTOR, "input[type='text']"),
            ],
            timeout=10,
        )
        pass_input = find_visible_input(
            driver,
            [
                (By.CSS_SELECTOR, "input[type='password']"),
                (By.CSS_SELECTOR, "input[name='password']"),
            ],
            timeout=10,
        )

        if user_input and pass_input:
            driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", user_input
            )
            user_input.click()
            user_input.clear()
            user_input.send_keys(login_user)

            driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", pass_input
            )
            pass_input.click()
            pass_input.clear()
            pass_input.send_keys(login_pass)

            submit_btn = wait_clickable(
                driver, By.CSS_SELECTOR, "button[type='submit'], div.submit"
            )
            submit_btn.click()
            WebDriverWait(driver, 20).until(lambda d: "/login" not in d.current_url)
        else:
            driver.get(HOME_URL)
            wait_presence(driver, By.TAG_NAME, "body")
    else:
        driver.get(HOME_URL)
        wait_presence(driver, By.TAG_NAME, "body")

    # 5-7. Buka halaman anime & pilih Set as Watching dari dropdown
    driver.get(ANIME_URL)
    open_list_dropdown_and_select_watching(driver, timeout=15)

    # 8. Simpan perubahan bila tombol Save muncul di modal (jika ada)
    save_btns = [
        el
        for el in driver.find_elements(
            By.XPATH,
            "//button[contains(.,'Save')] | //div[contains(@class,'save') and contains(.,'Save')]",
        )
        if el.is_displayed()
    ]
    if save_btns:
        save_btns[0].click()
    time.sleep(2)

    # Verifikasi masuk ke list Watching
    driver.get(f"{BASE_URL}/user/{USERNAME}/animelist/Watching")
    wait_presence(
        driver, By.XPATH, f"//a[contains(@href,'/anime/{ANIME_ID}/')]", timeout=20
    )
