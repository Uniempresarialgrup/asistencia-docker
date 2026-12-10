from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, ADMIN_USER, login_as


def test_tc0015_widget_accesibilidad_aumenta_texto_y_contraste(driver):
    driver.get(f"{BASE_URL}/auth")
    wait = WebDriverWait(driver, 10)
    toggle = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "section.accessibility-widget button.toggle-button")))
    toggle.click()

    panel = wait.until(EC.visibility_of_element_located((By.ID, "accessibility-panel")))
    assert "Texto: 100%" in panel.text

    font_btns = driver.find_elements(By.CSS_SELECTOR, "div.font-controls button.option-button")
    font_btns[1].click()  # Botón A+
    assert "Texto: 100%" not in driver.find_element(By.ID, "accessibility-panel").text

    contrast_btn = driver.find_element(By.CSS_SELECTOR, "button.contrast-button")
    contrast_btn.click()
    assert contrast_btn.get_attribute("aria-pressed") == "true"

    driver.find_element(By.CSS_SELECTOR, "button.reset-button").click()
    assert "Texto: 100%" in driver.find_element(By.ID, "accessibility-panel").text


def test_tc0016_responsive_mobile_sin_desbordamiento_horizontal(driver):
    driver.set_window_size(375, 812)
    login_as(driver, *ADMIN_USER)
    wait = WebDriverWait(driver, 10)
    burger = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "button.mobile-menu-toggle")))
    driver.execute_script("arguments[0].click();", burger)
    assert burger.get_attribute("aria-expanded") == "true"
    overflow = driver.execute_script("return document.documentElement.scrollWidth > document.documentElement.clientWidth;")
    assert not overflow, "Desbordamiento horizontal detectado en vista móvil (375x812)"
