import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException

BASE_URL = "https://opensource-demo.orangehrmlive.com/web/index.php"


class BasePage:
    """Shared Selenium helpers for OrangeHRM's Vue/OXD UI."""

    def __init__(self, driver, timeout: int = 20):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout, ignored_exceptions=[StaleElementReferenceException])

    def open(self, path: str) -> None:
        url = path if path.startswith("http") else f"{BASE_URL}/{path.lstrip('/')}"
        self.driver.get(url)
        self.wait_for_loader()

    def login(self, username: str = "Admin", password: str = "admin123") -> None:
        self.open("auth/login")
        if "/dashboard" in self.driver.current_url:
            return
        user_input = self.wait.until(EC.visibility_of_element_located((By.NAME, "username")))
        user_input.send_keys(username)
        self.driver.find_element(By.NAME, "password").send_keys(password)
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        self.wait.until(EC.url_contains("/dashboard"))
        self.wait_for_loader()

    def wait_for_loader(self, timeout: int = 15) -> None:
        """Wait for OrangeHRM loading spinners to disappear."""
        end_time = time.time() + timeout
        while time.time() < end_time:
            try:
                loaders = self.driver.find_elements(
                    By.CSS_SELECTOR, ".oxd-form-loader, .oxd-loading-spinner"
                )
                if not any(el.is_displayed() for el in loaders):
                    return
            except StaleElementReferenceException:
                pass
            time.sleep(0.2)

    def clear_and_type(self, element, text: str) -> None:
        """Clear Vue-controlled input reliably using Ctrl+A + Backspace."""
        self.scroll_into_view(element)
        element.click()
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(Keys.BACKSPACE)
        if text:
            element.send_keys(text)

    def scroll_into_view(self, element) -> None:
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)

    def click_js(self, element) -> None:
        self.scroll_into_view(element)
        self.driver.execute_script("arguments[0].click();", element)

    def find_group_by_label(self, label_text: str):
        """Find the .oxd-input-group container for a given label."""
        xpath = (
            f"//div[contains(@class,'oxd-input-group')]"
            f"[.//label[normalize-space()=\"{label_text}\"]]"
        )
        return self.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))

    def set_input_by_label(self, label_text: str, value: str) -> None:
        group = self.find_group_by_label(label_text)
        field = group.find_element(By.CSS_SELECTOR, "input, textarea")
        self.clear_and_type(field, value)

    def select_dropdown_by_label(self, label_text: str, option_text: str | None = None, index: int = 1) -> str:
        """Open an OXD select dropdown by label and pick option_text or the Nth real option."""
        group = self.find_group_by_label(label_text)
        trigger = group.find_element(By.CSS_SELECTOR, ".oxd-select-text")
        self.scroll_into_view(trigger)
        trigger.click()

        options = self.wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, ".oxd-select-dropdown .oxd-select-option")
            )
        )
        if option_text:
            for opt in options:
                if opt.text.strip().lower() == option_text.strip().lower():
                    chosen_text = opt.text.strip()
                    opt.click()
                    return chosen_text
            raise AssertionError(
                f"Option '{option_text}' not found in '{label_text}'. Available: {[o.text.strip() for o in options]}"
            )

        real_options = [o for o in options if o.text.strip() and "-- Select --" not in o.text]
        if not real_options:
            raise AssertionError(f"No selectable options found for '{label_text}'")
        target = real_options[min(index - 1, len(real_options) - 1)]
        chosen_text = target.text.strip()
        target.click()
        return chosen_text

    def select_autocomplete_by_label(self, label_text: str, search_text: str, exact_match: str | None = None) -> str:
        """Type into an OXD autocomplete input and click the matching dropdown option."""
        group = self.find_group_by_label(label_text)
        inp = group.find_element(By.CSS_SELECTOR, "input")
        self.clear_and_type(inp, search_text)

        def _ready_options(drv):
            opts = drv.find_elements(By.CSS_SELECTOR, ".oxd-autocomplete-dropdown .oxd-autocomplete-option")
            valid = [o for o in opts if o.text.strip() and "Searching" not in o.text]
            return valid if valid else False

        options = self.wait.until(_ready_options)
        if exact_match:
            for opt in options:
                if exact_match.lower() in opt.text.strip().lower():
                    text = opt.text.strip()
                    opt.click()
                    return text
        text = options[0].text.strip()
        options[0].click()
        return text

    def wait_for_toast(self, expected_text: str = "Success") -> str:
        toast = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".oxd-toast-content"))
        )
        text = toast.text.strip()
        assert expected_text.lower() in text.lower(), f"Expected '{expected_text}' in toast, got: '{text}'"
        return text
