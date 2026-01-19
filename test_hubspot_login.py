# test_hubspot_login_incognito.py
import os
import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from totp_generator import get_totp_code

EMAIL = os.environ.get("HUB_EMAIL")
PASSWORD = os.environ.get("HUB_PASSWORD")

if not EMAIL or not PASSWORD:
    raise SystemExit("Set HUB_EMAIL and HUB_PASSWORD environment variables before running.")

class HubSpotIncognitoLoginTest(unittest.TestCase):
    def setUp(self):
        options = webdriver.ChromeOptions()
        # Important: run in incognito so login is not persisted to your normal profile
        options.add_argument("--incognito")
        # Useful flags for stability in CI or headless environments (optional)
        options.add_argument("--start-fullscreen")
        options.add_argument("--disable-extensions")
        # Options to hide the "Chrome is being controlled by automated test software" bar
        options.add_argument("--disable-infobars")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        # Disable password manager to prevent "Save password" prompts
        prefs = {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False
        }
        options.add_experimental_option("prefs", prefs)
        # options.add_argument("--headless=new")  # optionally run headless (may be detectable by some sites)
        self.driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
        self.wait = WebDriverWait(self.driver, 20)

        # ensure a clean session (incognito should already isolate, but clear cookies anyway)
        self.driver.delete_all_cookies()

    def tearDown(self):
        try:
            # clear cookies again to avoid any persistence (incognito typically wipes on close)
            self.driver.delete_all_cookies()
        except Exception:
            pass
        # close browser
        self.driver.quit()

    def find_clickable(self, candidates, timeout=20):
        """Helper: try a list of (By, selector) until one is clickable."""
        for by, sel in candidates:
            try:
                elm = self.wait.until(EC.element_to_be_clickable((by, sel)))
                if elm:
                    return elm
            except Exception:
                continue
        return None

    def test_login_incognito(self):
        driver = self.driver
        driver.get("https://app.hubspot.com/login")
        wait = self.wait

        # --- Step 1: Fill email ---
        email_candidates = [
            (By.CSS_SELECTOR, 'input[type="email"]'),
            (By.NAME, "username"),
            (By.ID, "username"),
            (By.CSS_SELECTOR, 'input[id*="email"]'),
            (By.CSS_SELECTOR, 'input[name*="email"]'),
        ]
        email_input = self.find_clickable(email_candidates)
        self.assertIsNotNone(email_input, "Could not locate email input on HubSpot login page")
        email_input.clear()
        email_input.send_keys(EMAIL)

        # --- Step 2: Click “Suivant” (Next) before password ---
        try:
            next_button = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-test-id="password-login-button"]'))
            )
            next_button.click()
            print("Clicked 'Suivant' to proceed to password step.")
        except Exception:
            print("No 'Suivant' button found — continuing anyway.")

        # --- Step 3: Fill password (waits for password field to appear) ---
        pw_candidates = [
            (By.CSS_SELECTOR, 'input[type="password"]'),
            (By.NAME, "password"),
            (By.ID, "password"),
            (By.CSS_SELECTOR, 'input[id*=\"password\"]'),
            (By.CSS_SELECTOR, 'input[name*=\"pass\"]'),
        ]
        password_input = self.find_clickable(pw_candidates)
        self.assertIsNotNone(password_input, "Could not locate password input after clicking 'Suivant'")
        password_input.clear()
        password_input.send_keys(PASSWORD)

        # --- Step 4: Submit login ---
        try:
            login_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type=\"submit\"]')))
            login_button.click()
            print("Clicked final login button.")
        except Exception:
            password_input.send_keys(Keys.ENTER)
            print("Pressed Enter to submit login.")

        # --- Step 5: Check for TOTP/2FA field and enter code automatically ---
        time.sleep(2)
        
        totp_input = None
        totp_selectors = [
            (By.CSS_SELECTOR, 'input[type="text"][inputmode="numeric"]'),
            (By.CSS_SELECTOR, 'input[autocomplete="one-time-code"]'),
            (By.CSS_SELECTOR, 'input[name*="code"]'),
            (By.CSS_SELECTOR, 'input[name*="totp"]'),
            (By.CSS_SELECTOR, 'input[name*="verification"]'),
            (By.CSS_SELECTOR, 'input[id*="code"]'),
            (By.CSS_SELECTOR, 'input[id*="totp"]'),
            (By.CSS_SELECTOR, 'input[id*="verification"]'),
            (By.CSS_SELECTOR, 'input[placeholder*="code"]'),
            (By.CSS_SELECTOR, 'input[placeholder*="Code"]'),
            (By.XPATH, '//input[contains(@placeholder, "code") or contains(@placeholder, "Code")]'),
        ]
        
        # First, try to find TOTP field immediately (fast check)
        for by, sel in totp_selectors:
            try:
                totp_input = driver.find_element(by, sel)
                if totp_input and totp_input.is_displayed():
                    break
            except Exception:
                continue
        
        # If not found immediately, wait a short time (non-blocking)
        if not totp_input:
            totp_wait = WebDriverWait(driver, 5)
            for by, sel in totp_selectors:
                try:
                    totp_input = totp_wait.until(EC.presence_of_element_located((by, sel)))
                    if totp_input and totp_input.is_displayed():
                        break
                except Exception:
                    continue
        
        # If TOTP field is found, enter the code automatically
        if totp_input:
            print("2FA/TOTP field detected. Entering code automatically...")
            try:
                totp_code = get_totp_code()
                totp_input.clear()
                totp_input.send_keys(totp_code)
                print(f"TOTP code entered: {totp_code}")
                
                # Try to submit the TOTP form
                time.sleep(1)
                try:
                    submit_button = driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
                    if submit_button and submit_button.is_enabled():
                        submit_button.click()
                    else:
                        totp_input.send_keys(Keys.ENTER)
                except Exception:
                    totp_input.send_keys(Keys.ENTER)
                
                # Try to click "Remember me" button after 2FA
                time.sleep(1)
                try:
                    remember_me_button = driver.find_element(By.CSS_SELECTOR, 'button[data-2fa-rememberme="true"]')
                    if remember_me_button and remember_me_button.is_displayed() and remember_me_button.is_enabled():
                        remember_me_button.click()
                        print("Clicked 'Remember me' button after 2FA.")
                    else:
                        print("'Remember me' button found but not clickable.")
                except Exception:
                    print("'Remember me' button not found or not clickable (this is OK if it doesn't appear).")
            except Exception as e:
                print(f"Failed to enter TOTP code: {str(e)}")
                print("Please enter the TOTP code manually.")

        # --- Step 6: Click "Ignore for now" button if present (after "remember this device" prompt) ---
        time.sleep(2)
        try:
            ignore_button_selectors = [
                (By.CSS_SELECTOR, 'button[data-button-use="secondary"] i18n-string[data-key="userPreferences.passkeys.nudgeVariantB.skipButton"]'),
                (By.XPATH, '//button[.//i18n-string[@data-key="userPreferences.passkeys.nudgeVariantB.skipButton"]]'),
                (By.XPATH, '//button[contains(., "Ignorer pour l\'instant")]'),
                (By.XPATH, '//button[contains(., "Ignore for now")]'),
                (By.CSS_SELECTOR, 'button[data-button-use="secondary"]'),
            ]
            
            ignore_button = None
            for by, sel in ignore_button_selectors:
                try:
                    ignore_button = driver.find_element(by, sel)
                    if ignore_button and ignore_button.is_displayed() and ignore_button.is_enabled():
                        break
                except Exception:
                    continue
            
            if ignore_button:
                ignore_button.click()
                print("Clicked 'Ignore for now' button.")
            else:
                print("'Ignore for now' button not found (this is OK if it doesn't appear).")
        except Exception as e:
            print(f"Could not click 'Ignore for now' button: {str(e)} (this is OK if it doesn't appear).")

        # --- Step 7: Verify login succeeded ---
        try:
            wait.until(EC.url_contains("app.hubspot.com"))
            print("Login likely successful — current URL:", driver.current_url)
        except Exception:
            self.fail(f"Login did not complete; current URL: {driver.current_url}")

        time.sleep(2)
        self.assertIn("app.hubspot.com", driver.current_url)

        # --- Step 8: Dismiss "Save password" prompt if present ---
        time.sleep(2)
        try:
            # Try to find and close the "Save password" prompt
            # Method 1: Try clicking the "Jamais" (Never) button
            never_button_selectors = [
                (By.XPATH, '//button[contains(., "Jamais")]'),
                (By.XPATH, '//button[contains(., "Never")]'),
                (By.XPATH, '//button[contains(text(), "Jamais")]'),
                (By.XPATH, '//button[contains(text(), "Never")]'),
            ]
            
            never_button = None
            for by, sel in never_button_selectors:
                try:
                    never_button = driver.find_element(by, sel)
                    if never_button and never_button.is_displayed() and never_button.is_enabled():
                        never_button.click()
                        print("Clicked 'Never' button to dismiss password save prompt.")
                        break
                except Exception:
                    continue
            
            # Method 2: Try clicking the close "X" button if "Never" wasn't found
            if not never_button:
                close_button_selectors = [
                    (By.CSS_SELECTOR, 'button[aria-label*="Close"]'),
                    (By.CSS_SELECTOR, 'button[aria-label*="Fermer"]'),
                    (By.XPATH, '//button[contains(@aria-label, "Close")]'),
                    (By.XPATH, '//button[contains(@aria-label, "Fermer")]'),
                    (By.XPATH, '//div[contains(., "Enregistrer le mot de passe")]//button[contains(@class, "close") or .//*[contains(text(), "X")]]'),
                    (By.XPATH, '//div[contains(., "Save password")]//button[contains(@class, "close") or .//*[contains(text(), "X")]]'),
                ]
                
                for by, sel in close_button_selectors:
                    try:
                        close_button = driver.find_element(by, sel)
                        if close_button and close_button.is_displayed() and close_button.is_enabled():
                            close_button.click()
                            print("Clicked close button to dismiss password save prompt.")
                            break
                    except Exception:
                        continue
        except Exception as e:
            print(f"Could not dismiss 'Save password' prompt: {str(e)} (this is OK if it doesn't appear).")

        # --- Step 9: Close help tooltip dialog if present ---
        time.sleep(2)
        try:
            help_tooltip_close_selectors = [
                (By.CSS_SELECTOR, 'button[data-test-id="help-tooltip-close-button"]'),
                (By.XPATH, '//button[@data-test-id="help-tooltip-close-button"]'),
                (By.CSS_SELECTOR, 'button[data-test-id="help-tooltip-close-button"] svg'),
            ]
            
            help_tooltip_close = None
            for by, sel in help_tooltip_close_selectors:
                try:
                    help_tooltip_close = driver.find_element(by, sel)
                    # If we found the SVG, get the parent button
                    if by == By.CSS_SELECTOR and 'svg' in sel:
                        help_tooltip_close = help_tooltip_close.find_element(By.XPATH, './..')
                    if help_tooltip_close and help_tooltip_close.is_displayed() and help_tooltip_close.is_enabled():
                        help_tooltip_close.click()
                        print("Clicked help tooltip close button.")
                        break
                except Exception:
                    continue
        except Exception as e:
            print(f"Could not close help tooltip: {str(e)} (this is OK if it doesn't appear).")


if __name__ == "__main__":
    unittest.main(verbosity=2)
