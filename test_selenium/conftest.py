import os
import time
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.events import EventFiringWebDriver, AbstractEventListener

BASE_URL = os.getenv("UNITRACK_URL", "http://localhost:8080").rstrip("/")
SLOW_MO = float(os.getenv("SLOW_MO", "0"))

ADMIN_USER = ("admin@uniempresarial.edu.co", "Admin1234")
DOCENTE_USER = ("docente@uniempresarial.edu.co", "Docente123")
ESTUDIANTE_USER = ("estudiante@uniempresarial.edu.co", "Estudiante123")


class SlowMotionListener(AbstractEventListener):
    def __init__(self, delay: float):
        self.delay = delay

    def before_click(self, element, driver):
        driver.execute_script("arguments[0].style.outline='3px solid #ff5722';", element)
        time.sleep(self.delay)

    def after_click(self, element, driver):
        time.sleep(self.delay)

    def after_change_value_of(self, element, driver):
        time.sleep(self.delay * 0.7)

    def after_navigate_to(self, url, driver):
        time.sleep(self.delay)


def is_login_page(driver) -> bool:
    return len(driver.find_elements(By.CSS_SELECTOR, "main.auth-page")) > 0


@pytest.fixture(scope="function")
def driver():
    options = Options()
    if os.getenv("HEADLESS", "0") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    base_drv = webdriver.Chrome(options=options)
    base_drv.implicitly_wait(2)
    drv = EventFiringWebDriver(base_drv, SlowMotionListener(SLOW_MO)) if SLOW_MO > 0 else base_drv
    yield drv
    drv.quit()


def js_click(driver, element):
    if SLOW_MO > 0:
        driver.execute_script("arguments[0].style.outline='3px solid #ff5722';", element)
        time.sleep(SLOW_MO)
    driver.execute_script("arguments[0].click();", element)
    if SLOW_MO > 0:
        time.sleep(SLOW_MO * 0.6)


def login_as(driver, email: str, password: str):
    driver.get(f"{BASE_URL}/auth")
    wait = WebDriverWait(driver, 10)
    email_input = wait.until(EC.visibility_of_element_located((By.ID, "email")))
    pass_input = driver.find_element(By.ID, "password")
    email_input.clear()
    email_input.send_keys(email)
    pass_input.clear()
    pass_input.send_keys(password)
    submit_btn = driver.find_element(By.CSS_SELECTOR, "button.login-button[type='submit']")
    submit_btn.click()
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "aside.side-menu")))


def click_menu_link(driver, router_path: str):
    wait = WebDriverWait(driver, 10)
    btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f"#primary-navigation button.menu-link[routerlink='{router_path}']")))
    js_click(driver, btn)
    wait.until(lambda d: router_path in d.current_url)
