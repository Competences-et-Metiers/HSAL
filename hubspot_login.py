# hubspot_login.py
import os
import time
import argparse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from totp_generator import get_totp_code

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # python-dotenv not installed, skip loading .env file
    pass

# Read credentials from environment variables
EMAIL = os.environ.get("HUB_EMAIL")
PASSWORD = os.environ.get("HUB_PASSWORD")
if not EMAIL or not PASSWORD:
    raise SystemExit("Set HUB_EMAIL and HUB_PASSWORD environment variables before running.")

parser = argparse.ArgumentParser(description="HubSpot auto login")
parser.add_argument("--dev", action="store_true", help="Disable fullscreen and auto-refresh")
args = parser.parse_args()

# Configure webdriver (Chrome)
options = webdriver.ChromeOptions()
# Important: run in incognito so login is not persisted to your normal profile
#options.add_argument("--incognito")
# options.add_argument("--headless")  # uncomment if you want headless mode (no visible browser)
if not args.dev:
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
driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
wait = WebDriverWait(driver, 20)

def find_clickable(candidates, timeout=20):
    """Helper: try a list of (By, selector) until one is clickable."""
    for by, sel in candidates:
        try:
            elm = wait.until(EC.element_to_be_clickable((by, sel)))
            if elm:
                return elm
        except Exception:
            continue
    return None

def find_visible(candidates, timeout=20):
    """Helper: find the first visible element from candidates within timeout."""
    end_time = time.time() + timeout
    while time.time() < end_time:
        for by, sel in candidates:
            try:
                elm = driver.find_element(by, sel)
                if elm and elm.is_displayed():
                    return elm, (by, sel)
            except Exception:
                continue
        time.sleep(0.2)
    return None, None

try:
    # Ensure a clean session (incognito should already isolate, but clear cookies anyway)
    driver.delete_all_cookies()
    
    driver.get("https://app.hubspot.com/login")

    # --- Step 1: Fill email ---
    email_candidates = [
        (By.CSS_SELECTOR, 'input[type="email"]'),
        (By.NAME, "username"),
        (By.ID, "username"),
        (By.CSS_SELECTOR, 'input[id*="email"]'),
        (By.CSS_SELECTOR, 'input[name*="email"]'),
    ]
    email_input = find_clickable(email_candidates)
    if not email_input:
        raise RuntimeError("Could not locate email input on HubSpot login page")
    email_input.clear()
    email_input.send_keys(EMAIL)

    # --- Step 2: Check "Remember me" and click "Continue" on email step ---
    remember_me_candidates = [
        (By.CSS_SELECTOR, 'input#remember'),
        (By.CSS_SELECTOR, '[data-test-id="remember-me"] input[type="checkbox"]'),
        (By.CSS_SELECTOR, '[data-test-id="remember-me"]'),
    ]
    remember_me = None
    for by, sel in remember_me_candidates:
        try:
            remember_me = wait.until(EC.presence_of_element_located((by, sel)))
            if remember_me:
                break
        except Exception:
            continue
    if remember_me:
        try:
            if remember_me.get_attribute("type") == "checkbox":
                if not remember_me.is_selected():
                    driver.execute_script("arguments[0].click();", remember_me)
            else:
                driver.execute_script("arguments[0].click();", remember_me)
            print("Checked 'Remember me' on email step.")
        except Exception as e:
            print(f"Could not click 'Remember me' on email step: {str(e)}")
    else:
        print("'Remember me' checkbox not found on email step.")

    continue_candidates = [
        (By.CSS_SELECTOR, 'button[data-test-id="email-submit-button"]'),
        (By.XPATH, '//button[.//i18n-string[@data-key="loginV4.continue"]]'),
        (By.XPATH, '//button[contains(., "Continuer")]'),
        (By.XPATH, '//button[contains(., "Continue")]'),
    ]
    continue_button = find_clickable(continue_candidates)
    if continue_button:
        continue_button.click()
        print("Clicked 'Continue' on email step.")
    else:
        print("'Continue' button not found; attempting to proceed.")

    # --- Step 3: Click "Password" / "Suivant" button if required ---
    try:
        next_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-test-id="password-login-button"]'))
        )
        next_button.click()
        print("Clicked password step button.")
    except Exception:
        print("No password step button found; continuing anyway.")

    # --- Step 4: Fill password (waits for password field to appear) ---
    pw_candidates = [
        (By.CSS_SELECTOR, 'input[type="password"]'),
        (By.NAME, "password"),
        (By.ID, "password"),
        (By.CSS_SELECTOR, 'input[id*="password"]'),
        (By.CSS_SELECTOR, 'input[name*="pass"]'),
    ]
    password_input = find_clickable(pw_candidates)
    if not password_input:
        raise RuntimeError("Could not locate password input after clicking 'Suivant'")
    password_input.clear()
    password_input.send_keys(PASSWORD)

    # --- Step 5: Submit login ---
    try:
        login_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]')))
        login_button.click()
        print("Clicked final login button.")
    except Exception:
        password_input.send_keys(Keys.ENTER)
        print("Pressed Enter to submit login.")

    # --- Step 6: Check for TOTP/2FA field and enter code automatically ---
    totp_selectors = [
        (By.CSS_SELECTOR, 'input[data-test-id="two-factor-code-input"]'),
        (By.ID, "codeEntry"),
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
    
    totp_input, totp_locator = find_visible(totp_selectors, timeout=20)
    
    # If TOTP field is found, enter the code automatically
    if totp_input:
        print("2FA/TOTP field detected. Entering code automatically...")
        try:
            if totp_locator:
                totp_input = wait.until(EC.element_to_be_clickable(totp_locator))
            else:
                totp_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="text"]')))
            totp_code = get_totp_code()
            print(f"Generated TOTP code: {totp_code}")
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
                remember_me_candidates = [
                    (By.CSS_SELECTOR, 'button[data-test-id="2fa-remember-me-button"]'),
                    (By.XPATH, '//button[.//i18n-string[@data-key="twoFactorV4.rememberMe.rememberMeButton"]]'),
                    (By.XPATH, '//button[contains(., "Se souvenir de moi")]'),
                    (By.XPATH, '//button[contains(., "Remember me")]'),
                    (By.CSS_SELECTOR, 'button[data-2fa-rememberme="true"]'),
                ]
                remember_me_button = None
                for by, sel in remember_me_candidates:
                    try:
                        remember_me_button = driver.find_element(by, sel)
                        if remember_me_button and remember_me_button.is_displayed() and remember_me_button.is_enabled():
                            break
                    except Exception:
                        continue
                if remember_me_button and remember_me_button.is_displayed() and remember_me_button.is_enabled():
                    remember_me_button.click()
                    print("Clicked 'Remember me' button after 2FA.")
                else:
                    print("'Remember me' button found but not clickable.")
            except Exception:
                print("'Remember me' button not found or not clickable (this is OK if it doesn't appear).")
        except Exception as e:
            print(f"Failed to enter TOTP code: {repr(e)}")
            print("Please enter the TOTP code manually.")
    else:
        print("No TOTP field detected after password submit. Current URL:", driver.current_url)

    # --- Step 7: Click "Ignore for now" button if present (after "remember this device" prompt) ---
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

    # --- Step 8: Verify login succeeded ---
    try:
        wait.until(EC.url_contains("app.hubspot.com"))
        print("Login likely successful - current URL:", driver.current_url)
    except Exception:
        print("Login may have failed or is taking longer. Current URL:", driver.current_url)

    time.sleep(2)
    if "app.hubspot.com" not in driver.current_url:
        print("Warning: Login may not have completed successfully.")

    # --- Step 9: Dismiss "Save password" prompt if present ---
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

    # --- Step 10: Close help tooltip dialog if present ---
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

    # --- Step 11: Navigate to the reports dashboard page ---
    if args.dev:
        print("Dev mode: skipping reports dashboard navigation.")
    else:
        time.sleep(2)
        target_url = "https://app-eu1.hubspot.com/reports-dashboard/25868618/view/110464858?appliedIlsFilters=JTdCJTIyMTEwNDY0ODU4JTIyJTNBJTdCJTIyMC0zJTIyJTNBJTdCJTIyZmlsdGVycyUyMiUzQSU1QiU3QiUyMnByb3BlcnR5TmFtZSUyMiUzQSUyMmNsb3NlZGF0ZSUyMiUyQyUyMnByb3BlcnR5VHlwZSUyMiUzQSUyMmRhdGV0aW1lJTIyJTJDJTIyb3BlcmF0b3IlMjIlM0ElMjJJTl9USElTX1RJTUVfVU5JVCUyMiUyQyUyMnZhbHVlJTIyJTNBJTdCJTIycHJvcGVydHlUeXBlJTIyJTNBJTIyY2FsZW5kYXItZGF0ZSUyMiUyQyUyMm9wZXJhdGlvblR5cGUlMjIlM0ElMjJjYWxlbmRhci1kYXRlJTIyJTJDJTIyb3BlcmF0b3IlMjIlM0ElMjJJTl9USElTX1RJTUVfVU5JVCUyMiUyQyUyMnRpbWVVbml0JTIyJTNBJTIyV0VFSyUyMiUyQyUyMnRpbWVVbml0Q291bnQlMjIlM0ExJTdEJTJDJTIyc3lzdGVtR2VuZXJhdGVkJTIyJTNBdHJ1ZSU3RCU1RCUyQyUyMmRhdGFTb3VyY2VOYW1lJTIyJTNBJTIyREVBTCUyMiU3RCU3RCU3RA%3D%3D"
        print(f"Navigating to reports dashboard: {target_url}")
        driver.get(target_url)
        time.sleep(3)  # Wait for page to load

    # Keep the browser open and reload page every 1 minute
    if args.dev:
        print("Browser will remain open (dev mode). Press Ctrl+C to exit.")
    else:
        print("Browser will remain open. Page will reload every 1 minute. Press Ctrl+C to exit.")
    try:
        while True:
            time.sleep(60)
            if not args.dev:
                driver.refresh()
                print("Page reloaded.")
    except KeyboardInterrupt:
        print("\nShutting down...")

finally:
    # Optionally close the driver (uncomment if you want it to close automatically):
    # driver.quit()
    pass
