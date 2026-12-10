import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, ADMIN_USER, DOCENTE_USER, ESTUDIANTE_USER, login_as, is_login_page, js_click


def test_tc0001_login_exitoso_admin_carga_menu(driver):
    login_as(driver, *ADMIN_USER)
    opciones = [b.text.strip() for b in driver.find_elements(By.CSS_SELECTOR, "#primary-navigation button.menu-link")]
    assert "Usuarios" in opciones and "Grupos" in opciones, f"Menú incompleto para Admin: {opciones}"


def test_tc0002_login_credenciales_invalidas_muestra_alerta(driver):
    driver.get(f"{BASE_URL}/auth")
    wait = WebDriverWait(driver, 10)
    wait.until(EC.visibility_of_element_located((By.ID, "email"))).send_keys("noexiste@uniempresarial.edu.co")
    driver.find_element(By.ID, "password").send_keys("ClaveErronea999")
    driver.find_element(By.CSS_SELECTOR, "button.login-button[type='submit']").click()
    alert = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p.text-danger[role='alert']")))
    assert len(alert.text.strip()) > 3
    assert is_login_page(driver)


def test_tc0003_registro_nuevo_usuario_desde_boton_registrate(driver):
    driver.get(f"{BASE_URL}/auth")
    wait = WebDriverWait(driver, 10)
    reg_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "p.register-link button[routerlink='/registrarse']")))
    reg_btn.click()
    wait.until(EC.visibility_of_element_located((By.ID, "register-title")))

    unique_email = f"qa_{int(time.time())}@uniempresarial.edu.co"
    driver.find_element(By.ID, "first-name").send_keys("Juan")
    driver.find_element(By.ID, "last-name").send_keys("Automatizado")
    driver.find_element(By.ID, "register-email").send_keys(unique_email)
    driver.find_element(By.ID, "register-phone").send_keys("3105551234")

    prog_select = driver.find_element(By.ID, "register-program")
    wait.until(lambda d: len(Select(prog_select).options) > 1)
    Select(prog_select).select_by_index(1)

    driver.find_element(By.ID, "new-password").send_keys("Prueba2026*")
    driver.find_element(By.ID, "confirm-password").send_keys("Prueba2026*")

    submit = driver.find_element(By.CSS_SELECTOR, "button.register-button[type='submit']")
    wait.until(lambda d: submit.is_enabled())
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit)
    submit.click()

    wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "p.text-success[role='status']")) > 0 or is_login_page(d))


def test_tc0004_login_vacio_no_envia(driver):
    driver.get(f"{BASE_URL}/auth")
    wait = WebDriverWait(driver, 10)
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.login-button[type='submit']"))).click()
    assert is_login_page(driver)


def test_tc0005_cierre_sesion_desde_boton_menu(driver):
    login_as(driver, *DOCENTE_USER)
    wait = WebDriverWait(driver, 10)
    logout_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "aside.side-menu button.logout-button")))
    js_click(driver, logout_btn)
    wait.until(lambda d: is_login_page(d))
    assert is_login_page(driver)
