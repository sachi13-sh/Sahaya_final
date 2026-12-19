import json
import os
import re
import sqlite3
import shutil
import subprocess
import sys
import time
import unittest
import urllib.request
import urllib.error
import zipfile
from pathlib import Path
from urllib.parse import urlparse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@Sahaya.org")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@Sahaya2026")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend-react"
DRIVER_DIR = BACKEND_DIR / "drivers"
DRIVER_EXE = DRIVER_DIR / "msedgedriver.exe"
SCREENSHOT_DIR = PROJECT_ROOT / "selenium_screenshots"
DB_PATH = BACKEND_DIR / "sahaya.db"


def find_edge_binary():
    for path in (
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Microsoft Edge (msedge.exe) not found on this machine.")


def ensure_edge_driver(edge_bin):
    """Uses local Microsoft-signed msedgedriver.exe or downloads matching version automatically."""
    if DRIVER_EXE.exists():
        return str(DRIVER_EXE)

    DRIVER_DIR.mkdir(parents=True, exist_ok=True)
    cmd = f'(Get-Item "{edge_bin}").VersionInfo.ProductVersion'
    edge_ver = subprocess.check_output(["powershell", "-NoProfile", "-Command", cmd], text=True).strip()
    zip_path = DRIVER_DIR / "edgedriver.zip"

    for base in ("https://msedgedriver.microsoft.com", "https://msedgedriver.azureedge.net"):
        try:
            urllib.request.urlretrieve(f"{base}/{edge_ver}/edgedriver_win64.zip", str(zip_path))
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(str(DRIVER_DIR))
            zip_path.unlink()
            if DRIVER_EXE.exists():
                return str(DRIVER_EXE)
        except Exception:
            continue
    raise RuntimeError(f"Could not obtain msedgedriver.exe for Edge {edge_ver}.")


def fetch_otp_from_db(email):
    """Reads verification_code from SQLite for the registered email."""
    if not os.path.exists(DB_PATH):
        return None
    conn = sqlite3.connect(DB_PATH)
    try:
        row = conn.execute(
            "SELECT verification_code FROM users WHERE lower(email) = ?",
            (email.lower(),),
        ).fetchone()
        return str(row[0]).strip() if row and row[0] else None
    finally:
        conn.close()


def api_post(path, payload):
    req = urllib.request.Request(
        f"{BACKEND_URL}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(path, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    req = urllib.request.Request(f"{BACKEND_URL}{path}", headers=headers)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_driver():
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1366,900")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    return webdriver.Chrome(options=options)

class SahayaE2ETests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend_process = None
        cls.frontend_process = None
        cls.driver = None

        if not cls.url_is_ready(f"{BACKEND_URL}/api/v1/health"):
            backend_port = urlparse(BACKEND_URL).port or 8000
            cls.backend_process = subprocess.Popen(
                [
                    sys.executable, "-m", "uvicorn", "app.main:app",
                    "--host", "127.0.0.1", "--port", str(backend_port),
                ],
                cwd=str(BACKEND_DIR),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            cls.wait_for_url(f"{BACKEND_URL}/api/v1/health")

        if not cls.url_is_ready(FRONTEND_URL):
            frontend_port = urlparse(FRONTEND_URL).port or 5173
            node_command = shutil.which("node")
            vite_script = FRONTEND_DIR / "node_modules" / "vite" / "bin" / "vite.js"
            if not node_command or not vite_script.exists():
                raise RuntimeError("Node.js and frontend dependencies are required to start Vite for Selenium.")
            cls.frontend_process = subprocess.Popen(
                [node_command, str(vite_script), "--host", "127.0.0.1", "--port", str(frontend_port)],
                cwd=str(FRONTEND_DIR),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            cls.wait_for_url(FRONTEND_URL)

        cls.driver = build_driver()
        cls.wait = WebDriverWait(cls.driver, 10)

    @classmethod
    def tearDownClass(cls):
        if cls.driver:
            cls.driver.quit()
        if cls.frontend_process:
            cls.frontend_process.terminate()
        if cls.backend_process:
            cls.backend_process.terminate()

    @staticmethod
    def url_is_ready(url):
        try:
            with urllib.request.urlopen(url, timeout=1):
                return True
        except (urllib.error.URLError, TimeoutError):
            return False

    @classmethod
    def wait_for_url(cls, url, timeout=20):
        deadline = time.time() + timeout
        while time.time() < deadline:
            if cls.url_is_ready(url):
                return
            time.sleep(0.25)
        raise RuntimeError(f"Required service did not start: {url}")

    def snap(self, name):
        self.driver.save_screenshot(os.path.join(SCREENSHOT_DIR, f"{name}.png"))

    def clear_session(self):
        self.driver.execute_script("localStorage.clear(); sessionStorage.clear();")

    def safe_click(self, element):
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(0.2)
        try:
            element.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", element)

    def ensure_verified_user_session(self):
        """Reuses active non-admin session from TC-03 or provisions one via /api/v1/auth/verify-email."""
        self.driver.get(f"{FRONTEND_URL}/")
        raw = self.driver.execute_script(
            "return localStorage.getItem('Sahaya_session') || sessionStorage.getItem('Sahaya_session');"
        )
        if raw:
            try:
                parsed = json.loads(raw)
                if parsed.get("token") and parsed.get("user", {}).get("role") != "admin":
                    return
            except Exception:
                pass

        email = f"verified_{int(time.time())}@example.com"
        reg_data = api_post(
            "/api/v1/auth/register",
            {
                "full_name": "Verified Student",
                "email": email,
                "password": "TestPass@123",
                "state": "Karnataka",
                "city_district": "Hubballi",
            },
        )
        otp = reg_data.get("dev_otp") or fetch_otp_from_db(email)
        verify_data = api_post("/api/v1/auth/verify-email", {"email": email, "otp_code": otp})
        session_json = json.dumps(
            {"token": verify_data["access_token"], "user": verify_data["user"]}
        )
        self.driver.execute_script(
            "localStorage.setItem('Sahaya_session', arguments[0]);"
            "sessionStorage.setItem('Sahaya_session', arguments[0]);",
            session_json,
        )

    def create_verified_session(self, name="Selenium Test User"):
        email = f"selenium_{int(time.time() * 1000)}@example.com"
        registration = api_post(
            "/api/v1/auth/register",
            {
                "full_name": name,
                "email": email,
                "password": "TestPass@123",
                "state": "Karnataka",
                "city_district": "Hubballi",
            },
        )
        otp = registration.get("dev_otp") or fetch_otp_from_db(email)
        if not otp:
            raise AssertionError(f"No test OTP is available for {email}")
        verified = api_post("/api/v1/auth/verify-email", {"email": email, "otp_code": otp})
        return {
            "token": verified["access_token"],
            "user": verified["user"],
            "email": email,
            "password": "TestPass@123",
        }

    def install_session(self, session, path="/"):
        self.driver.get(FRONTEND_URL)
        encoded = json.dumps({"token": session["token"], "user": session["user"]})
        self.driver.execute_script(
            "localStorage.setItem('Sahaya_session', arguments[0]);"
            "sessionStorage.setItem('Sahaya_session', arguments[0]);",
            encoded,
        )
        self.driver.get(f"{FRONTEND_URL}{path}")

    def test_01_landing_page_and_emergency_112(self):
        """TC-01: Landing page renders hero CTA and emergency 112 link."""
        self.driver.get(f"{FRONTEND_URL}/")
        cta = self.wait.until(
            EC.visibility_of_element_located((By.PARTIAL_LINK_TEXT, "Get Support"))
        )
        emergency = self.driver.find_element(By.CSS_SELECTOR, 'a[href="tel:112"]')
        self.assertTrue(cta.is_displayed())
        self.assertTrue(emergency.is_displayed())
        self.snap("01_landing_page")

    def test_02_unauthenticated_route_guard(self):
        """TC-02: Protected routes redirect unauthenticated visitors to /login."""
        self.clear_session()
        for protected_path in ("/finder", "/results", "/chat", "/directory", "/admin"):
            self.driver.get(f"{FRONTEND_URL}{protected_path}")
            self.wait.until(EC.url_contains("/login"))
            self.assertIn("/login", self.driver.current_url)
        self.snap("02_auth_gate_redirect")

    def test_03_user_registration_and_otp_verification(self):
        """TC-03: New user registration and 6-digit OTP verification."""
        self.clear_session()
        self.driver.get(f"{FRONTEND_URL}/login")

        create_tab = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//*[contains(text(), 'Create account')]"))
        )
        create_tab.click()

        unique_email = f"student_{int(time.time())}@example.com"
        self.wait.until(EC.visibility_of_element_located((By.ID, "reg-name"))).send_keys("Test Student")
        self.driver.find_element(By.ID, "reg-email").send_keys(unique_email)
        self.driver.find_element(By.ID, "reg-password").send_keys("TestPass@123")
        self.driver.find_element(By.ID, "reg-state").send_keys("Karnataka")
        self.driver.find_element(By.ID, "reg-city").send_keys("Hubballi")

        self.snap("03a_registration_form")
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, 'form button[type="submit"]'))

        otp_field = self.wait.until(EC.visibility_of_element_located((By.ID, "verify-otp")))
        self.snap("03b_otp_prompt")

        body_text = self.driver.find_element(By.TAG_NAME, "body").text
        match = re.search(r"\b(\d{6})\b", body_text)
        otp_code = match.group(1) if match else fetch_otp_from_db(unique_email)
        self.assertIsNotNone(otp_code, "OTP code was neither displayed on screen nor stored in DB.")

        otp_field.clear()
        otp_field.send_keys("000000")
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, 'form button[type="submit"]'))
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[role="alert"]')))
        self.assertIn("Invalid verification code", self.driver.find_element(By.CSS_SELECTOR, '[role="alert"]').text)

        self.safe_click(self.driver.find_element(By.XPATH, "//button[normalize-space()='Resend code']"))
        self.wait.until(
            lambda d: "new 6-digit verification code" in d.find_element(By.TAG_NAME, "body").text
        )
        otp_code = fetch_otp_from_db(unique_email)
        otp_field = self.driver.find_element(By.ID, "verify-otp")
        otp_field.clear()
        otp_field.send_keys(otp_code)
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, 'form button[type="submit"]'))

        self.wait.until(lambda d: "/login" not in d.current_url)
        self.snap("03c_verified_session")

    def test_04_guided_support_finder_workflow(self):
        """TC-04: Verified user accesses Guided Support Finder and views results."""
        self.ensure_verified_user_session()
        self.driver.get(f"{FRONTEND_URL}/finder")
        self.wait.until(lambda d: "/login" not in d.current_url)
        time.sleep(0.8)
        self.snap("04a_guided_finder")

        option_btns = self.driver.find_elements(By.CSS_SELECTOR, "main button, form button")
        for btn in option_btns:
            if btn.is_displayed() and btn.get_attribute("type") != "submit":
                btn.click()
                break

        submit_btns = self.driver.find_elements(By.CSS_SELECTOR, 'button[type="submit"]')
        if submit_btns and submit_btns[0].is_displayed():
            submit_btns[0].click()
            time.sleep(1.2)
            self.snap("04b_support_results")

    def test_05_verified_directory_access_and_search(self):
        """TC-05: Verified user loads Support Directory and filters resources."""
        self.ensure_verified_user_session()
        self.driver.get(f"{FRONTEND_URL}/directory")
        self.wait.until(lambda d: "/login" not in d.current_url)
        time.sleep(0.8)
        search_inputs = self.driver.find_elements(
            By.CSS_SELECTOR, 'input[type="search"], input[type="text"]'
        )
        if search_inputs and search_inputs[0].is_displayed():
            search_inputs[0].send_keys("Police")
            time.sleep(0.8)
        self.snap("05_verified_directory")

    def test_06_rbac_blocks_regular_user_from_admin(self):
        """TC-06: Role-based access control blocks non-admin users from /admin."""
        self.ensure_verified_user_session()
        self.driver.get(f"{FRONTEND_URL}/admin")
        self.wait.until(EC.url_contains("/finder"))
        self.assertIn("/finder", self.driver.current_url)
        self.snap("06_rbac_non_admin_blocked")

    def test_07_admin_login_rejects_untrusted_credentials(self):
        """TC-07: Admin portal blocks untrusted emails and shows Access Denied alert."""
        self.clear_session()
        self.driver.get(f"{FRONTEND_URL}/admin/login")
        email_input = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="email"]'))
        )
        pass_input = self.driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')

        email_input.send_keys("intruder@random.com")
        pass_input.send_keys("WrongPassword123")
        self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()

        alert = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, '[role="alert"]'))
        )
        self.assertIn("Access Denied", alert.text)
        self.snap("07_admin_access_denied")

    def test_08_admin_login_and_dashboard_access(self):
        """TC-08: Trusted admin logs in and accesses Admin Dashboard."""
        self.clear_session()
        self.driver.get(f"{FRONTEND_URL}/admin/login")
        email_input = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="email"]'))
        )
        pass_input = self.driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')

        email_input.clear()
        email_input.send_keys(ADMIN_EMAIL)
        pass_input.clear()
        pass_input.send_keys(ADMIN_PASSWORD)
        self.snap("08a_admin_login_filled")

        self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
        self.wait.until(lambda d: d.current_url.rstrip("/").endswith("/admin"))
        time.sleep(1.0)
        self.snap("08b_admin_dashboard")
        self.assertTrue(self.driver.current_url.rstrip("/").endswith("/admin"))

    def test_09_mobile_viewport_responsiveness(self):
        """TC-09: Landing page renders cleanly at mobile 390x844 without horizontal overflow."""
        try:
            self.driver.set_window_size(390, 844)
            self.driver.get(f"{FRONTEND_URL}/")
            self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'a[href="tel:112"]')))
            overflow = self.driver.execute_script(
                "return document.documentElement.scrollWidth > document.documentElement.clientWidth;"
            )
            self.snap("09_mobile_responsive")
            self.assertFalse(overflow, "Horizontal overflow detected on mobile viewport.")
        finally:
            self.driver.set_window_size(1366, 900)

    def test_10_login_type_switch_opens_admin_portal(self):
        """TC-10: Login page clearly switches between user and admin sign-in."""
        self.driver.get(f"{FRONTEND_URL}/login")
        self.safe_click(self.driver.find_element(By.XPATH, "//button[normalize-space()='Login as Admin']"))
        self.wait.until(EC.url_contains("/admin/login"))
        self.assertIn("Admin Sign In", self.driver.find_element(By.TAG_NAME, "body").text)
        self.safe_click(self.driver.find_element(By.LINK_TEXT, "← Member Sign In / Register"))
        self.wait.until(EC.url_contains("/login"))
        self.assertTrue(
            self.driver.find_elements(By.XPATH, "//button[normalize-space()='Login as User']")
        )

    def test_11_user_login_and_logout(self):
        """TC-11: Verified user can sign in through the UI and sign out cleanly."""
        account = self.create_verified_session()
        self.driver.get(f"{FRONTEND_URL}/login")
        self.driver.find_element(By.ID, "login-email").send_keys(account["email"])
        self.driver.find_element(By.ID, "login-password").send_keys(account["password"])
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, 'form button[type="submit"]'))
        self.wait.until(EC.url_contains("/finder"))
        self.assertIn(account["email"], self.driver.execute_script(
            "return localStorage.getItem('Sahaya_session')"
        ))

        self.safe_click(self.driver.find_element(By.XPATH, "//button[normalize-space()='Sign out']"))
        self.wait.until(EC.url_to_be(f"{FRONTEND_URL}/"))
        self.assertIsNone(self.driver.execute_script(
            "return localStorage.getItem('Sahaya_session')"
        ))

    def test_12_unverified_user_login_routes_to_otp(self):
        """TC-12: Login by an unverified user opens the email verification step."""
        email = f"pending_{int(time.time() * 1000)}@example.com"
        api_post(
            "/api/v1/auth/register",
            {
                "full_name": "Pending Verification",
                "email": email,
                "password": "TestPass@123",
            },
        )
        self.driver.get(f"{FRONTEND_URL}/login")
        self.driver.find_element(By.ID, "login-email").send_keys(email)
        self.driver.find_element(By.ID, "login-password").send_keys("TestPass@123")
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, 'form button[type="submit"]'))
        self.wait.until(EC.visibility_of_element_located((By.ID, "verify-otp")))
        self.assertIn("not verified", self.driver.find_element(By.TAG_NAME, "body").text.lower())

    def test_13_language_switch_persists(self):
        """TC-13: English, Hindi, and Kannada language controls update and persist."""
        self.driver.get(f"{FRONTEND_URL}/")
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, '[aria-label="Hindi"]'))
        self.assertIn("सहायता खोजें", self.driver.find_element(By.TAG_NAME, "body").text)
        self.driver.refresh()
        self.assertIn("सहायता खोजें", self.driver.find_element(By.TAG_NAME, "body").text)
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, '[aria-label="Kannada"]'))
        self.assertIn("ಸಹಾಯ ಹುಡುಕಿ", self.driver.find_element(By.TAG_NAME, "body").text)
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, '[aria-label="English"]'))

    def test_14_finder_validates_steps_and_returns_emergency_guidance(self):
        """TC-14: Finder requires selections and renders P0 guidance and emergency contacts."""
        account = self.create_verified_session()
        self.install_session(account, "/finder")
        continue_button = self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Continue']"
        )
        self.assertFalse(continue_button.is_enabled())
        self.safe_click(self.driver.find_element(
            By.XPATH,
            "//button[contains(@class,'choice-tile') and .//span[normalize-space()='Domestic violence']]",
        ))
        self.safe_click(continue_button)

        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, '[data-urgency="P0"]'))
        self.safe_click(self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Continue']"
        ))
        self.safe_click(self.driver.find_element(
            By.XPATH, "//button[contains(@class,'choice-tile') and .//span[normalize-space()='Under 18']]"
        ))
        self.safe_click(self.driver.find_element(By.ID, "finder-state"))
        self.driver.find_element(By.ID, "finder-state").send_keys("Karnataka")
        self.driver.find_element(By.ID, "finder-district").send_keys("Hubballi")
        self.driver.find_element(By.ID, "finder-ephemeral").send_keys("Selenium privacy test note")
        self.safe_click(self.driver.find_element(
            By.XPATH, "//button[normalize-space()='See options']"
        ))

        self.wait.until(EC.url_contains("/results"))
        body = self.wait.until(
            lambda d: d.find_element(By.TAG_NAME, "body").text
            if "Here is what can help" in d.find_element(By.TAG_NAME, "body").text
            else False
        )
        self.assertIn("danger now", body.lower())
        self.assertIn("1098", body)
        self.assertTrue(self.driver.find_elements(By.CSS_SELECTOR, 'a[href="tel:112"]'))
        self.assertTrue(self.driver.find_elements(By.CSS_SELECTOR, ".contact-card"))
        self.snap("14_p0_guidance_results")

        self.safe_click(self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Start over']"
        ))
        self.wait.until(EC.url_contains("/finder"))
        step_one_heading = self.wait.until(
            EC.visibility_of_element_located((By.XPATH, "//h1[normalize-space()='What is happening?']"))
        )
        self.assertTrue(step_one_heading.is_displayed())

    def test_15_results_route_fetches_guidance_without_navigation_state(self):
        """TC-15: Direct Results visits fetch the default support guidance."""
        account = self.create_verified_session()
        self.install_session(account, "/results")
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".contact-card")))
        self.assertIn("Here is what can help", self.driver.find_element(By.TAG_NAME, "body").text)
        self.assertTrue(self.driver.find_elements(By.CSS_SELECTOR, 'a[href^="tel:"]'))

    def test_16_directory_search_empty_state_and_contact_details(self):
        """TC-16: Directory search filters live results and exposes verified contact details."""
        account = self.create_verified_session()
        self.install_session(account, "/directory")
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".contact-card")))
        search = next(
            element for element in self.driver.find_elements(By.CSS_SELECTOR, 'input[type="search"]')
            if element.is_displayed()
        )
        search.send_keys("selenium-no-match-999")
        self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(),'No verified services matched')]")))
        self.safe_click(self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Clear filters']"
        ))
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".contact-card")))

        card = self.driver.find_element(By.CSS_SELECTOR, ".contact-card")
        self.assertTrue(card.find_elements(By.CSS_SELECTOR, 'a[href^="tel:"]'))
        reach_toggle = card.find_element(By.CSS_SELECTOR, ".reach-toggle")
        self.safe_click(reach_toggle)
        self.assertEqual("true", reach_toggle.get_attribute("aria-expanded"))

    def test_17_mobile_directory_filters_open_and_apply(self):
        """TC-17: Mobile directory filters open in a dialog and can be applied."""
        account = self.create_verified_session()
        self.driver.set_window_size(390, 844)
        self.install_session(account, "/directory")
        self.safe_click(self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Filters']"
        ))
        dialog = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, '[role="dialog"][aria-modal="true"]'))
        )
        self.assertTrue(dialog.is_displayed())
        self.safe_click(dialog.find_element(
            By.XPATH, ".//button[normalize-space()='Show results']"
        ))
        self.wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, '[role="dialog"]')))
        self.driver.set_window_size(1366, 900)

    def test_18_chat_page_privacy_emergency_and_input_states(self):
        """TC-18: Chat page shows privacy/emergency guidance and resets draft state."""
        account = self.create_verified_session()
        self.install_session(account, "/chat")
        self.assertTrue(self.driver.find_elements(By.CSS_SELECTOR, 'a[href="tel:112"]'))
        privacy = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".chat-privacy"))
        )
        self.assertIn("not saved by Sahaya", privacy.text)
        composer = self.driver.find_element(By.ID, "chat-message")
        send_button = self.driver.find_element(
            By.XPATH, "//form[contains(@class,'chat-composer')]//button[@type='submit']"
        )
        self.assertFalse(send_button.is_enabled())
        composer.send_keys("A Selenium chat integration check.")
        self.assertTrue(send_button.is_enabled())
        self.safe_click(self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Start a new chat']"
        ))
        self.assertEqual("", self.driver.find_element(By.ID, "chat-message").get_attribute("value"))
        self.assertNotIn("A Selenium chat integration check.", self.driver.find_element(
            By.CSS_SELECTOR, ".chat-transcript"
        ).text)

    def test_19_styleguide_route_renders(self):
        """TC-19: The component and design-token styleguide is reachable."""
        self.driver.get(f"{FRONTEND_URL}/styleguide")
        self.wait.until(lambda d: "/styleguide" in d.current_url)
        self.assertTrue(self.driver.find_element(By.TAG_NAME, "main").is_displayed())
        self.assertIn("Sahaya", self.driver.find_element(By.TAG_NAME, "body").text)

    def test_20_admin_login_shows_dashboard_and_stats(self):
        """TC-20: Trusted admin signs in and loads organization statistics and records."""
        self.clear_session()
        self.driver.get(f"{FRONTEND_URL}/admin/login")
        self.driver.find_element(By.CSS_SELECTOR, 'input[type="email"]').send_keys(ADMIN_EMAIL)
        self.driver.find_element(By.CSS_SELECTOR, 'input[type="password"]').send_keys(ADMIN_PASSWORD)
        self.safe_click(self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]'))
        self.wait.until(lambda d: d.current_url.rstrip("/").endswith("/admin"))
        self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(),'Verified directory administration')]")
        ))
        self.wait.until(lambda d: not d.find_elements(
            By.XPATH, "//*[contains(text(),'Loading directory records')]"
        ))
        self.assertTrue(self.driver.find_elements(By.CSS_SELECTOR, ".stats-row"))
        self.assertTrue(self.driver.find_elements(By.CSS_SELECTOR, ".data-table"))

    def test_21_admin_can_create_update_and_delete_organisation(self):
        """TC-21: Admin organisation management supports create, update and delete."""
        from selenium.common.exceptions import StaleElementReferenceException

        login = api_post("/api/admin/login", {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        account = {"token": login["access_token"], "user": login["user"]}
        self.install_session(account, "/admin")
        self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(),'Verified directory administration')]")
        ))

        org_name = f"Selenium Service {int(time.time())}"
        self.safe_click(self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Add organisation']"
        ))
        self.driver.find_element(By.ID, "org-name").send_keys(org_name)
        self.driver.find_element(By.ID, "org-helpline").send_keys("1800123456")
        self.driver.find_element(By.ID, "org-state").send_keys("Karnataka")
        self.driver.find_element(By.ID, "org-city").send_keys("Hubballi")
        self.safe_click(self.driver.find_element(
            By.XPATH, "//div[@role='dialog']//button[normalize-space()='Save']"
        ))

        row_xpath = f"//tr[.//td[contains(normalize-space(),'{org_name}')]]"
        stale_wait = WebDriverWait(self.driver, 10, ignored_exceptions=[StaleElementReferenceException])

        stale_wait.until(EC.visibility_of_element_located((By.XPATH, row_xpath)))
        stale_wait.until(EC.element_to_be_clickable((By.XPATH, f"{row_xpath}//button[normalize-space()='Edit']"))).click()

        city = stale_wait.until(EC.visibility_of_element_located((By.ID, "org-city")))
        city.clear()
        city.send_keys("Dharwad")
        self.safe_click(self.driver.find_element(
            By.XPATH, "//div[@role='dialog']//button[normalize-space()='Save']"
        ))
        stale_wait.until(lambda d: "Dharwad" in d.find_element(By.XPATH, row_xpath).text)

        stale_wait.until(EC.element_to_be_clickable((By.XPATH, f"{row_xpath}//button[normalize-space()='Delete']"))).click()
        self.wait.until(EC.alert_is_present())
        self.driver.switch_to.alert.accept()
        stale_wait.until(EC.invisibility_of_element_located((By.XPATH, row_xpath)))

    def test_22_admin_logout_removes_session_and_protects_dashboard(self):
        """TC-22: Admin logout removes the session and prevents dashboard access."""
        login = api_post("/api/admin/login", {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        self.install_session({"token": login["access_token"], "user": login["user"]}, "/admin")
        self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(),'Verified directory administration')]")
        ))
        self.safe_click(self.driver.find_element(By.XPATH, "//button[normalize-space()='Sign out']"))
        self.wait.until(EC.url_to_be(f"{FRONTEND_URL}/"))
        self.driver.get(f"{FRONTEND_URL}/admin")
        self.wait.until(EC.url_contains("/login"))
        self.assertIn("/login", self.driver.current_url)

    def test_23_ai_chat_reply_when_gemini_is_configured(self):
        """TC-23: A configured Gemini integration returns a visible assistant reply."""
        health = api_get("/api/v1/health")
        if not health.get("ai_configured"):
            self.skipTest("GEMINI_API_KEY is not configured for the backend.")

        account = self.create_verified_session()
        self.install_session(account, "/chat")
        self.driver.find_element(By.ID, "chat-message").send_keys(
            "I need general support. Reply briefly and do not request personal details."
        )
        self.safe_click(self.driver.find_element(
            By.XPATH, "//form[contains(@class,'chat-composer')]//button[@type='submit']"
        ))
        WebDriverWait(self.driver, 35).until(lambda d: (
            len(d.find_elements(By.CSS_SELECTOR, ".chat-transcript > .chat-message-assistant")) >= 2
            or d.find_elements(By.CSS_SELECTOR, ".chat-error[role='alert']")
        ))
        errors = self.driver.find_elements(By.CSS_SELECTOR, ".chat-error[role='alert']")
        if errors:
            self.fail(f"Gemini chat returned an error: {errors[0].text}")
        self.assertGreaterEqual(
            len(self.driver.find_elements(
                By.CSS_SELECTOR, ".chat-transcript > .chat-message-assistant"
            )),
            2,
        )

    def test_24_admin_api_rejects_regular_user(self):
        """TC-24: Admin statistics endpoints reject user-role tokens."""
        account = self.create_verified_session()
        self.install_session(account)
        with self.assertRaises(urllib.error.HTTPError) as response:
            api_get("/api/v1/admin/stats", token=account["token"])
        self.assertEqual(403, response.exception.code)
        response.exception.close()



    def _submit_admin_tier_case(self, org_name: str, tier_value: str):
        res = api_post("/api/admin/login", {
            "email": "admin@sahaya.org",
            "password": "Admin@Sahaya2026",
        })
        admin_session = {
            "token": res.get("token") or res.get("access_token"),
            "user": res.get("user") or {"id": 1, "full_name": "Admin", "email": "admin@sahaya.org", "role": "admin"},
        }
        self.install_session(admin_session, "/admin")
        add_btn = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(., 'Add organisation')]")
        ))
        self.safe_click(add_btn)
        modal = self.wait.until(EC.presence_of_element_located((By.XPATH, "//form[.//label[contains(., 'Organisation name')]]")))
        org_input = modal.find_element(By.XPATH, ".//label[contains(., 'Organisation name')]/following::input[1]")
        org_input.clear()
        org_input.send_keys(org_name)
        tier_input = modal.find_element(By.XPATH, ".//label[contains(., 'Service tier')]/following::input[1]")
        tier_input.clear()
        tier_input.send_keys(tier_value)
        helpline_input = modal.find_element(By.XPATH, ".//label[contains(., 'Helpline number')]/following::input[1]")
        helpline_input.clear()
        helpline_input.send_keys("181")
        save_btn = modal.find_element(By.XPATH, ".//button[@type='submit' or contains(., 'Save')]")
        self.safe_click(save_btn)

    def test_25_admin_service_tier_valid_a_accepted(self):
        """TC-25 (EP Valid Partition 1): Service tier 'A' is accepted and saved."""
        unique_name = f"EP Tier A Support {int(time.time())}"
        self._submit_admin_tier_case(unique_name, "A")
        self.wait.until(lambda d: unique_name in d.find_element(By.TAG_NAME, "body").text)
        self.assertIn(unique_name, self.driver.find_element(By.TAG_NAME, "body").text)

    def test_26_admin_service_tier_valid_c_accepted(self):
        """TC-26 (EP Valid Partition 2): Service tier 'C' is accepted and saved."""
        unique_name = f"EP Tier C Support {int(time.time())}"
        self._submit_admin_tier_case(unique_name, "C")
        self.wait.until(lambda d: unique_name in d.find_element(By.TAG_NAME, "body").text)
        self.assertIn(unique_name, self.driver.find_element(By.TAG_NAME, "body").text)

    def test_27_admin_service_tier_invalid_d_rejected(self):
        """TC-27 (EP Invalid Partition): Service tier 'D' is rejected with validation error."""
        rejected_name = f"EP Tier D Rejected {int(time.time())}"
        self._submit_admin_tier_case(rejected_name, "D")
        alert = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[role='alert'], .alert-error")))
        self.assertTrue(len(alert.text.strip()) > 0)
        self.assertNotIn(rejected_name, self.driver.find_element(By.CSS_SELECTOR, "table").text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
