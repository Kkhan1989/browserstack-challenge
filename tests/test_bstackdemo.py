# tests/test_bstackdemo.py
from selenium.common.exceptions import WebDriverException, NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils.env import get_demo_creds

BASE_URL = "https://www.bstackdemo.com/signin"  # go straight to sign-in page










# =====================================================================
# LOGIN HELPERS + TEST
# =====================================================================
def _wait_dom_ready(driver, timeout=25):
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )


def _scroll_into_view(driver, el):
    try:
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    except WebDriverException:
        pass


def _js_click(driver, el):
    try:
        driver.execute_script("arguments[0].click();", el)
        return True
    except WebDriverException:
        return False


def _safe_click(wait, locator, driver):
    el = wait.until(EC.element_to_be_clickable(locator))
    _scroll_into_view(driver, el)
    try:
        el.click()
    except Exception:
        _js_click(driver, el)


def _pick_from_dropdown(wait, container_id, text, driver):
    """Handle custom div-based dropdowns (mobile-friendly, retries once)."""
    # 1) Open dropdown
    _safe_click(wait, (By.ID, container_id), driver)

    # 2) Ensure options are rendered; if not, tap container again (mobile quirk)
    try:
        wait.until(EC.presence_of_element_located((
            By.XPATH, f"//div[@id='{container_id}']//div[contains(@class,'option')]"
        )))
    except Exception:
        _safe_click(wait, (By.ID, container_id), driver)

    # 3) Pick the exact option
    opt = wait.until(EC.element_to_be_clickable((
        By.XPATH, f"//div[@id='{container_id}']//div[contains(@class,'option') and normalize-space()='{text}']"
    )))
    _scroll_into_view(driver, opt)
    if not _js_click(driver, opt):
        opt.click()


def _js_get(driver, script):
    try:
        return driver.execute_script(script)
    except WebDriverException:
        return None



def _post_login_ok(driver, user):
    # Any of these indicates success
    u = _js_get(driver, "return window.localStorage && localStorage.getItem('username');")
    if u == user:
        return True
    tok = _js_get(driver, "return window.localStorage && (localStorage.getItem('jwt') || localStorage.getItem('token'));")
    if tok:
        return True
    try:
        btn = driver.find_element(By.ID, "login-btn")
        if not btn.is_displayed():
            return True
    except NoSuchElementException:
        return True
    has_logout = _js_get(
        driver,
        "return !!(document.querySelector('#logout, [data-testid=\"logout\"], [data-test=\"logout\"], .user, .profile'));"
    )
    return bool(has_logout)


def _do_login(driver, user, pw, timeout=35):
    wait = WebDriverWait(driver, timeout)

    # Username / Password (custom dropdowns)
    _pick_from_dropdown(wait, "username", user, driver)
    _pick_from_dropdown(wait, "password", pw, driver)

    # Click login
    _safe_click(wait, (By.ID, "login-btn"), driver)

    # Composite success check
    WebDriverWait(driver, timeout).until(lambda d: _post_login_ok(d, user))



# ------------------------
# Test: Login only
# ------------------------
def test_login_only(driver):
    user, pw = get_demo_creds()

    # Load sign-in page with modal present
    driver.get(BASE_URL)
    _wait_dom_ready(driver, timeout=25)

    # Try once; if hiccup, refresh and retry once
    try:
        _do_login(driver, user, pw, timeout=45)
    except Exception:
        driver.get(BASE_URL)
        _wait_dom_ready(driver, timeout=25)
        _do_login(driver, user, pw, timeout=55)










# =====================================================================
# SAMSUNG FILTER HELPERS + TEST
# =====================================================================
def _filter_samsung(driver, timeout=35):
    """
    Apply the Samsung filter. Supports both:
      - Checkbox UI:  <input type="checkbox" value="samsung"> wrapped by <label>
      - Pill/button UI: <button>Samsung</button> or <p>Samsung</p>
    """
    wait = WebDriverWait(driver, timeout)

    # 0) Make sure the filter area is present (post-login)
    try:
        filters = wait.until(EC.presence_of_element_located((
            By.XPATH, "//div[contains(@class,'filters')]"
        )))
        driver.execute_script("arguments[0].scrollIntoView({block:'start'});", filters)
    except Exception:
        pass  # some builds place it slightly differently—continue

    # 1) Try checkbox version first
    try:
        label = WebDriverWait(driver, 8).until(EC.element_to_be_clickable((
            By.XPATH, "//input[@type='checkbox' and translate(@value,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')='samsung']/.."
        )))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", label)
        try:
            label.click()
        except Exception:
            driver.execute_script("arguments[0].click();", label)
    except Exception:
        # 2) Fallback: pill/button UI
        pill = wait.until(EC.element_to_be_clickable((
            By.XPATH, "//button[normalize-space()='Samsung'] | //p[normalize-space()='Samsung']"
        )))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", pill)
        try:
            pill.click()
        except Exception:
            driver.execute_script("arguments[0].click();", pill)

    # 3) Confirm Samsung/Galaxy items are visible
    wait.until(EC.presence_of_element_located((
        By.XPATH, "//div[contains(@class,'shelf-item')]//p[contains(., 'Galaxy') or contains(., 'Samsung')]"
    )))

def _all_visible_titles(driver, attempts: int = 3, pause: float = 0.4):
    """
    Return product titles using a single JS DOM snapshot to avoid stale element refs.
    Retries a couple of times in case the grid re-renders right after the filter.
    """
    script = """
      try {
        const nodes = document.querySelectorAll(
          "div.shelf-item .shelf-item__title, \
           div.shelf-item p.shelf-item__title"
        );
        return Array.from(nodes).map(n => (n.textContent || "").trim()).filter(Boolean);
      } catch(e) { return []; }
    """
    for _ in range(attempts):
        titles = driver.execute_script(script) or []
        if titles:
            return titles
        import time; time.sleep(pause)
    return []




# ------------------------
# Test: Samsung filter only
# ------------------------
def test_filter_samsung_only(driver):
    """Login → apply Samsung filter → assert Samsung/Galaxy items are shown."""
    user, pw = get_demo_creds()

    driver.get(BASE_URL)
    _wait_dom_ready(driver, timeout=25)

    _do_login(driver, user, pw, timeout=40)
    _filter_samsung(driver, timeout=35)

    titles = _all_visible_titles(driver)
    assert titles, "No products visible after applying Samsung filter."
    assert any(("Galaxy" in t or "Samsung" in t) for t in titles), \
        f"Expected Samsung/Galaxy products, got: {titles}"
    









# =====================================================================
# FAVOURITES HELPERS + TESTS
# =====================================================================
import time

# --- find the first *Samsung* product card + its title ---
def _first_samsung_card_and_title(driver, timeout=25):
    wait = WebDriverWait(driver, timeout)
    # find the first card whose title mentions Galaxy or Samsung
    title_el = wait.until(EC.presence_of_element_located((
        By.XPATH,
        "(//div[contains(@class,'shelf-item')]//p[contains(@class,'shelf-item__title')][contains(., 'Galaxy') or contains(., 'Samsung')])[1]"
    )))
    card = title_el.find_element(By.XPATH, "./ancestor::div[contains(@class,'shelf-item')]")
    title = title_el.text.strip()
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", card)
    return card, title

# --- click the heart inside a given card (with soft confirmation) ---
def _click_heart_in_card(driver, card, timeout=12):
    # prefer the heart inside the stopper area (more stable on mobile)
    heart = card.find_element(By.XPATH, ".//div[contains(@class,'shelf-stopper')]//button")
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", heart)

    def _on():
        cls  = (heart.get_attribute("class") or "")
        aria = (heart.get_attribute("aria-pressed") or "").lower()
        state= (heart.get_attribute("data-state") or "").lower()
        return ("clicked" in cls or
                "MuiIconButton-colorSecondary" in cls or
                aria == "true" or state in {"on", "true"})

    # If it's already on, we're done (avoid toggling it off by mistake)
    if _on():
        return

    import time

    def _try_click():
        try:
            heart.click()
        except Exception:
            driver.execute_script("arguments[0].click();", heart)

    # First attempt
    _try_click()
    end = time.time() + timeout
    while time.time() < end:
        if _on():
            return
        time.sleep(0.2)

    # If it didn't turn on, try a scroll nudge + click again (maybe we toggled it off-on/off)
    driver.execute_script("window.scrollBy(0, -60);")
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", heart)
    _try_click()
    end = time.time() + timeout
    while time.time() < end:
        if _on():
            return
        time.sleep(0.2)

    # Final: if it's still off but was initially on, try one more time to force ON
    if not _on():
        # one hard JS click as a last resort
        driver.execute_script("arguments[0].click();", heart)
        time.sleep(0.6)
        if not _on():
            raise AssertionError("Heart never reached the selected state on the S22 view.")





# --- open favourites via header if possible, else direct URL ---
def _open_favourites_via_header_or_url(driver, timeout=25):
    try:
        el = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.ID, "favourites")))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        try:
            el.click()
        except Exception:
            driver.execute_script("arguments[0].click();", el)
    except Exception:
        driver.get("https://www.bstackdemo.com/favourites")

    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )
    WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.XPATH, "//main//div[contains(@class,'shelf-container')]"))
    )
    # If the list is empty, give the SPA one reload chance
    titles = _visible_favourite_titles(driver)
    if not titles:
        try:
            driver.refresh()
            WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located((By.XPATH, "//main//div[contains(@class,'shelf-container')]"))
            )
        except Exception:
            pass


def _visible_favourite_titles(driver):
    return [
        e.text.strip() for e in driver.find_elements(
            By.XPATH, "//div[contains(@class,'shelf-item')]//p[contains(@class,'shelf-item__title')]"
        )
    ]

# --- keep S20+ click-only helper (no cross-page assert) ---
def _favorite_galaxy_s20_plus_click_only(driver, timeout=35):
    wait = WebDriverWait(driver, timeout)
    card = wait.until(EC.presence_of_element_located((
        By.XPATH,
        "//div[contains(@class,'shelf-item')]//p[normalize-space()='Galaxy S20+']/ancestor::div[contains(@class,'shelf-item')]"
    )))
    _click_heart_in_card(driver, card, timeout=10)

def _fav_state_persisted(driver, expected_title: str | None = None):
    """
    True if localStorage has any favourites (or one matching expected_title).
    Works across different key names (favourites/favorites).
    """
    script = """
    try {
      const keys = Object.keys(localStorage || {});
      for (const k of keys) {
        if (!/favou?rites?/i.test(k)) continue;
        const raw = localStorage.getItem(k);
        if (!raw) continue;
        let data = null;
        try { data = JSON.parse(raw); } catch(e) { data = raw; }
        if (Array.isArray(data)) {
          // objects with title/name OR plain strings
          const titles = data.map(x => (x && (x.title || x.name || x.product || x.toString())).toString());
          return { ok: titles.length > 0, titles };
        }
        if (typeof data === 'string' && data.length > 0) {
          return { ok: true, titles: [data] };
        }
      }
    } catch(e) {}
    return { ok: false, titles: [] };
    """
    res = driver.execute_script(script) or {"ok": False, "titles": []}
    if not res.get("ok"):
        return False
    if expected_title:
        return any(expected_title in t for t in res.get("titles", []))
    return True


def _wait_fav_persisted(driver, expected_title: str | None = None, timeout: int = 8):
    import time
    end = time.time() + timeout
    while time.time() < end:
        if _fav_state_persisted(driver, expected_title):
            return True
        time.sleep(0.2)
    return False









# ------------------------
# Test: Favourite Galaxy S20+ (click only, no verification)
# ------------------------
def test_favorite_galaxy_s20_plus(driver):
    """Login → filter Samsung → click favourite on Galaxy S20+ (no further verification)."""
    user, pw = get_demo_creds()
    driver.get("https://www.bstackdemo.com/signin")
    _wait_dom_ready(driver, timeout=25)
    _do_login(driver, user, pw, timeout=40)
    _filter_samsung(driver, timeout=40)
    _favorite_galaxy_s20_plus_click_only(driver, timeout=45)




# ------------------------
# Test: Favourite Galaxy S20+ if present, else fallback to first Samsung - (Optional) S20+ end-to-end — falls back to “any Samsung” if S20+ tile isn’t present on a small viewport.
# ------------------------
def test_favorite_galaxy_s20_plus_full(driver):
    user, pw = get_demo_creds()
    driver.get("https://www.bstackdemo.com/signin")
    _wait_dom_ready(driver, timeout=25)
    _do_login(driver, user, pw, timeout=40)

    _filter_samsung(driver, timeout=60)

    try:
        _favorite_galaxy_s20_plus_click_only(driver, timeout=30)
        wanted = "Galaxy S20+"
        _wait_fav_persisted(driver, wanted, timeout=10)

    except Exception:
        card, wanted = _first_samsung_card_and_title(driver, timeout=25)
        _click_heart_in_card(driver, card, timeout=10)

    _open_favourites_via_header_or_url(driver, timeout=35)
    end = time.time() + 20
    while time.time() < end:
        titles = _visible_favourite_titles(driver)
        if any(wanted in t for t in titles):
            return
        time.sleep(0.5)
    titles = _visible_favourite_titles(driver)
    assert any(wanted in t for t in titles), f"Expected '{wanted}' in favourites, got: {titles}"
