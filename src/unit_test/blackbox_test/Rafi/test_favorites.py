import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://anilist.co"
USERNAME = "nwh"

ANIME_ID = "1535"        # Death Note
MANGA_ID = "30002"       # Berserk
CHARACTER_ID = "71"      # L Lawliet

CHROME_BINARY = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
USER_DATA_DIR = r"C:\selenium-profile"

ANIME_URL = f"{BASE_URL}/anime/{ANIME_ID}"
MANGA_URL = f"{BASE_URL}/manga/{MANGA_ID}"
CHARACTER_URL = f"{BASE_URL}/character/{CHARACTER_ID}"
FAVORITES_URL = f"{BASE_URL}/user/{USERNAME}/favorites"

FAV_BTN_CSS = "div.actions > div.favourite"
REORDER_XPATH = (
    "(//div[contains(@class, 'favourites')][.//*[contains(text(), 'Reorder')]]"
    "//*[contains(text(), 'Reorder')])[1]"
)


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.binary_location = CHROME_BINARY
    options.add_argument(f"--user-data-dir={USER_DATA_DIR}")
    options.add_argument("--start-maximized")

    drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


def wait_for_clickable(driver, by, locator, timeout=15):
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, locator))
    )


def fav_item_xpath(media_type, media_id):
    return (
        f"//a[contains(@class, 'favourite') and "
        f"contains(@href, '/{media_type}/{media_id}')]"
    )


def open_favorites_page(driver, timeout=15):
    driver.get(FAVORITES_URL)
    WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )
    time.sleep(1.5)


def is_in_favorites(driver, media_type, media_id, timeout=15):
    open_favorites_page(driver, timeout=timeout)
    items = driver.find_elements(By.XPATH, fav_item_xpath(media_type, media_id))
    return len(items) > 0


def click_favorite_on_page(driver, media_url, timeout=15):
    driver.get(media_url)
    fav_btn = wait_for_clickable(driver, By.CSS_SELECTOR, FAV_BTN_CSS, timeout=timeout)
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", fav_btn)
    time.sleep(0.5)
    fav_btn.click()
    time.sleep(2.5)


def wait_for_media_in_favorites(driver, media_type, media_id, timeout=25):
    open_favorites_page(driver, timeout=timeout)
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located(
            (By.XPATH, fav_item_xpath(media_type, media_id))
        )
    )


def wait_for_media_removed_from_favorites(driver, media_type, media_id, timeout=25):
    open_favorites_page(driver, timeout=timeout)
    return WebDriverWait(driver, timeout).until(
        EC.invisibility_of_element_located(
            (By.XPATH, fav_item_xpath(media_type, media_id))
        )
    )


# 1. Add Anime to Favorites
def test_add_anime_to_favorites(driver):
    if not is_in_favorites(driver, "anime", ANIME_ID):
        click_favorite_on_page(driver, ANIME_URL)
    wait_for_media_in_favorites(driver, "anime", ANIME_ID)


# 2. Add Manga to Favorites
def test_add_manga_to_favorites(driver):
    if not is_in_favorites(driver, "manga", MANGA_ID):
        click_favorite_on_page(driver, MANGA_URL)
    wait_for_media_in_favorites(driver, "manga", MANGA_ID)


# 3. Add Character to Favorites
def test_add_character_to_favorites(driver):
    if not is_in_favorites(driver, "character", CHARACTER_ID):
        click_favorite_on_page(driver, CHARACTER_URL)
    wait_for_media_in_favorites(driver, "character", CHARACTER_ID)


# 4. Update Favorites Order
def test_update_favorites_order(driver):
    open_favorites_page(driver)

    reorder_btn = wait_for_clickable(driver, By.XPATH, REORDER_XPATH)
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", reorder_btn)
    reorder_btn.click()
    time.sleep(1)

    items = WebDriverWait(driver, 15).until(
        lambda d: d.find_elements(
            By.CSS_SELECTOR, "div.favourites-wrap.anime > a.favourite.media"
        )
    )
    assert len(items) >= 2, "Butuh minimal 2 item anime favorites untuk mengubah urutan"

    first_href_before = items[0].get_attribute("href")
    second_href_before = items[1].get_attribute("href")

    actions = ActionChains(driver)
    actions.click_and_hold(items[1]).move_to_element(items[0]).release().perform()
    time.sleep(1)

    save_btns = driver.find_elements(
        By.XPATH, "//*[contains(text(), 'Save') or contains(text(), 'Done')]"
    )
    if save_btns:
        save_btns[0].click()
        time.sleep(1)

    driver.refresh()
    updated_items = WebDriverWait(driver, 15).until(
        lambda d: d.find_elements(
            By.CSS_SELECTOR, "div.favourites-wrap.anime > a.favourite.media"
        )
    )
    first_href_after = updated_items[0].get_attribute("href")

    assert first_href_after != first_href_before or first_href_after == second_href_before


# 5. Remove Anime from Favorites
def test_remove_anime_from_favorites(driver):
    if is_in_favorites(driver, "anime", ANIME_ID):
        click_favorite_on_page(driver, ANIME_URL)
    wait_for_media_removed_from_favorites(driver, "anime", ANIME_ID)
