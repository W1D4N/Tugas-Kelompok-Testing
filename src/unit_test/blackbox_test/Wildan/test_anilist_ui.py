import re
import sys
import time
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

USERNAME = "wi8and"
ANIME_ID = 14131
ANIME_URL = "https://anilist.co/anime/14131/Girls-und-Panzer/"
LIST_URL = f"https://anilist.co/user/{USERNAME}/animelist"
ROW = f"//*[contains(@class,'entry')][.//a[contains(@href,'/anime/{ANIME_ID}')]]"
LINK = f"//a[contains(@href,'/anime/{ANIME_ID}')]"
EDIT_ICON = ".edit, .entry-dropdown, .more"
ADD_BTN = ".actions .list .add"
POPUP_CSS = ".list-editor-wrap, .list-editor, .el-dialog, [role=dialog]"

LOWER = "translate(normalize-space(text()),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')"

# Chrome opens by itself and reuses this profile (keeps your AniList login)
PROFILE = r"C:\selenium_chrome_profile"
opts = Options()
opts.add_argument(f"--user-data-dir={PROFILE}")
opts.add_argument("--start-maximized")
opts.add_argument("--disable-blink-features=AutomationControlled")
opts.add_experimental_option("excludeSwitches", ["enable-automation"])

try:
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)
except Exception:
    driver = webdriver.Chrome(options=opts)
wait = WebDriverWait(driver, 20)


# ---------- small helpers ----------
def find_visible(rest, root=None, timeout=8):
    """Wait for a visible element. 'rest' is an XPath without the leading // ."""
    prefix = ".//" if root is not None else "//"
    ctx = root if root is not None else driver

    def f(d):
        for e in ctx.find_elements(By.XPATH, prefix + rest):
            if e.is_displayed():
                return e
        return False

    return WebDriverWait(driver, timeout).until(f, message=f"Element not found/visible: {rest[:80]}")


def by_text(text):
    return f"*[{LOWER}='{text.lower()}']"


def label_input(label):
    return f"*[contains({LOWER},'{label.lower()}')]/following::input[1]"


trace = []  # notes about what happened, written to debug.txt on failure


def get_popup(timeout=8):
    def f(d):
        for e in d.find_elements(By.CSS_SELECTOR, POPUP_CSS):
            if e.is_displayed() and "save" in e.text.lower():
                return e
        # fallback: any visible box that looks like an editor/dialog/modal and has a Save button
        for e in d.find_elements(By.XPATH, "//*[contains(@class,'editor') or contains(@class,'dialog') or contains(@class,'modal')]"):
            if e.is_displayed() and "save" in e.text.lower():
                return e
        return False

    return WebDriverWait(driver, timeout).until(f, message="List editor popup did not open")


def close_modal():
    for e in driver.find_elements(By.CSS_SELECTOR, POPUP_CSS):
        if e.is_displayed():
            try:
                e.find_element(By.CSS_SELECTOR, ".el-dialog__headerbtn").click()
            except Exception:
                ActionChains(driver).send_keys(Keys.ESCAPE).perform()
            time.sleep(1)
            return


def dump_debug(label):
    """On failure, save what the page looks like so selectors can be fixed."""
    try:
        with open("debug.txt", "a", encoding="utf-8") as f:
            f.write(f"\n\n######## {label} | {driver.current_url}\n")
            f.write("TRACE:\n" + "\n".join(trace) + "\n\n")
            actions = driver.find_elements(By.CSS_SELECTOR, ".actions")
            f.write("ANIME PAGE .actions HTML:\n" + (actions[0].get_attribute("outerHTML")[:6000] if actions else "(none)") + "\n\n")
            rows = driver.find_elements(By.XPATH, ROW)[:1]
            f.write("ROW HTML:\n" + (rows[0].get_attribute("outerHTML")[:6000] if rows else "(none)") + "\n\n")
            # every visible element whose own text is exactly 'Save', with 5 levels of parents
            save_html = driver.execute_script("""
                var out = [];
                document.querySelectorAll('*').forEach(function (e) {
                    if (e.children.length === 0 && e.offsetParent !== null && e.textContent.trim().toLowerCase() === 'save') {
                        var p = e;
                        for (var i = 0; i < 5 && p.parentElement; i++) p = p.parentElement;
                        out.push(p.outerHTML.slice(0, 20000));
                    }
                });
                return out.join('\\n=====\\n');
            """)
            f.write("HTML AROUND VISIBLE 'Save' BUTTON:\n" + (save_html or "(no visible Save button)") + "\n")
    except Exception as ex:
        trace.append(f"dump_debug error: {ex}")
    trace.clear()


# ---------- anilist actions ----------
def open_list():
    close_modal()
    driver.get(LIST_URL)
    try:
        WebDriverWait(driver, 8).until(EC.element_to_be_clickable((
            By.XPATH, "//div[contains(@class,'filter-group')]//div[normalize-space()='All'] | //a[normalize-space()='All']"
        ))).click()
        time.sleep(1)
    except Exception:
        pass


def in_list(timeout=15, attempts=2):
    for _ in range(attempts):
        open_list()
        try:
            WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.XPATH, LINK)))
            return True
        except TimeoutException:
            pass
    return False


def get_row():
    open_list()
    row = wait.until(EC.presence_of_element_located((By.XPATH, ROW)),
                     message="Anime row not found in your anime list")
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", row)
    ActionChains(driver).move_to_element(row).perform()
    return row


def open_editor():
    """Open the list editor popup. Tries: edit icon on the list page, then the status button / dropdown on the anime page."""
    # way 1: edit icon on the list page
    try:
        get_row().find_element(By.CSS_SELECTOR, EDIT_ICON).click()
        try:
            return get_popup(5)
        except TimeoutException:
            find_visible(by_text("edit"), timeout=3).click()
            return get_popup(5)
    except Exception as ex:
        trace.append(f"way 1 (list page edit icon) failed: {type(ex).__name__}: {str(getattr(ex, 'msg', ex))[:150]}")

    # way 2 + 3: anime page
    driver.get(ANIME_URL)
    box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".actions .list")),
                     message="'.actions .list' not found on anime page")
    # way 2: click the main status button
    try:
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ADD_BTN))).click()
        return get_popup(4)
    except Exception as ex:
        trace.append(f"way 2 (click status button) failed: {type(ex).__name__}")
    # way 3: open the dropdown and choose 'Open List Editor'
    ActionChains(driver).move_to_element(box).perform()
    try:
        find_visible(by_text("open list editor"), timeout=2).click()
        return get_popup(5)
    except Exception:
        pass
    for k in box.find_elements(By.CSS_SELECTOR, "[class*=dropdown], [class*=arrow], [class*=icon], i, svg"):
        try:
            k.click()
            find_visible(by_text("open list editor"), timeout=2).click()
            return get_popup(5)
        except Exception:
            continue
    trace.append("way 3 (dropdown > Open List Editor) failed")
    raise TimeoutException("Could not open the list editor (see debug.txt)")


def add_to_list(timeout=20):
    """Clicks 'Add to List'. Returns False if the anime was already in the list."""
    btn = WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ADD_BTN)),
        message=f"Button '{ADD_BTN}' not found on the anime page (not logged in? captcha?)")
    if "add to list" not in btn.text.lower():
        return False
    btn.click()
    time.sleep(3)
    try:  # if the editor popup opened, press Save so the entry is really stored
        find_visible(by_text("save"), timeout=3).click()
    except TimeoutException:
        pass
    time.sleep(3)
    close_modal()
    return True


def ensure_in_list():
    driver.get(ANIME_URL)
    try:
        add_to_list(timeout=5)
    except TimeoutException:
        pass


def delete_entry():
    popup = open_editor()
    find_visible(by_text("delete"), root=popup).click()
    time.sleep(1)
    try:
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".el-message-box__btns .el-button--primary"))).click()
    except TimeoutException:
        for word in ("delete", "yes", "ok", "confirm"):
            try:
                find_visible(by_text(word), timeout=2).click()
                break
            except TimeoutException:
                continue
    time.sleep(2)
    close_modal()


def ensure_not_in_list():
    if in_list(timeout=8, attempts=1):
        delete_entry()


def pick_status(popup, name):
    find_visible(label_input("status"), root=popup).click()
    time.sleep(1)
    option = f"*[self::li or contains(@class,'el-select-dropdown__item')][normalize-space(.)='{name}']"
    find_visible(option, timeout=5).click()


def fill(popup, field, value):
    box = find_visible(label_input(field), root=popup)
    box.click()
    box.send_keys(Keys.CONTROL + "a")
    box.send_keys(str(value))


def edit_entry(status=None, progress=None, score=None):
    popup = open_editor()
    if status:
        pick_status(popup, status)
    if progress is not None:
        fill(popup, "progress", progress)
    if score is not None:
        fill(popup, "score", score)
    find_visible(by_text("save"), root=popup).click()
    time.sleep(3)
    close_modal()


def read_field(field):
    """Open the editor and read a field's current value, then close it."""
    popup = open_editor()
    value = find_visible(label_input(field), root=popup).get_attribute("value")
    close_modal()
    return value


# ---------- tests ----------
def test_1():
    ensure_not_in_list()
    driver.get(ANIME_URL)
    assert add_to_list(), "Anime was already in the list and could not be removed first."
    assert in_list(), "Anime is not in the list after being added."
    return "Girls und Panzer was added to the list successfully."


def test_2():
    ensure_in_list()
    edit_entry(status="Completed")
    status = read_field("status")
    assert "completed" in status.lower(), f"Status was not changed to Completed. Current status: {status}"
    return "Anime status was changed to Completed successfully."


def test_3():
    ensure_in_list()
    edit_entry(status="Watching", progress=1)
    before = int(re.search(r"\d+", read_field("progress")).group())
    edit_entry(progress=before + 1)
    after = int(re.search(r"\d+", read_field("progress")).group())
    assert after == before + 1, f"Episode progress did not increase ({before} -> {after})."
    return f"Episode progress increased from {before} to {after}."


def test_4():
    ensure_in_list()
    edit_entry(score=9)
    score = read_field("score")
    assert "9" in score, f"Score was not updated to 9. Score value: {score}"
    return "Anime score was changed to 9 successfully."


def test_5():
    ensure_in_list()
    delete_entry()
    assert not in_list(timeout=5, attempts=1), "Anime is still in the list after being deleted."
    return "Girls und Panzer was deleted from the list successfully."


TESTS = {
    "1": ("test_1_add_anime_to_list", "Add Anime to List", test_1),
    "2": ("test_2_update_anime_status", "Update Anime Status", test_2),
    "3": ("test_3_update_episode_progress", "Update Episode Progress", test_3),
    "4": ("test_4_update_anime_score", "Update Anime Score", test_4),
    "5": ("test_5_delete_anime_from_list", "Delete Anime from List", test_5),
}


def main():
    single = bool(sys.argv[1:])
    nums = sys.argv[1:] or list(TESTS)
    bad = [n for n in nums if n not in TESTS]
    if bad:
        print(f"Invalid test number: {', '.join(bad)}")
        print("Valid numbers: 1, 2, 3, 4, 5")
        driver.quit()
        return

    open("debug.txt", "w").close()
    start = time.time()
    failures = 0
    try:
        for n in nums:
            fname, title, func = TESTS[n]
            print(f"{fname} (__main__.{fname})")
            print(f"UI-{n}: {title} ... ", end="", flush=True)
            try:
                print(f"[PASS] UI-{n}: {func()}")
                print("ok")
            except Exception as e:
                failures += 1
                dump_debug(fname)
                msg = (e.msg if hasattr(e, "msg") and e.msg else str(e)).strip().splitlines()
                print(f"[FAIL] UI-{n}: {title} -> {type(e).__name__}: {msg[0] if msg else ''}")
                print("FAIL")
            print()
        if single:
            input("\nTest finished. Press Enter to close the browser...")
    finally:
        driver.quit()

    print("\n" + "-" * 70)
    print(f"Ran {len(nums)} test{'s' if len(nums) > 1 else ''} in {time.time() - start:.3f}s\n")
    print("OK" if not failures else f"FAILED (failures={failures}) - page details saved in debug.txt")


if __name__ == "__main__":
    main()
