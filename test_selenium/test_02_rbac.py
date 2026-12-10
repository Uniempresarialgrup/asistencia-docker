from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, ADMIN_USER, DOCENTE_USER, ESTUDIANTE_USER, login_as, is_login_page, click_menu_link, js_click


def test_tc0006_acceso_directo_sin_sesion_redirige_a_login(driver):
    driver.get(f"{BASE_URL}/grupos")
    WebDriverWait(driver, 10).until(lambda d: is_login_page(d))
    assert is_login_page(driver)


def test_tc0007_menu_y_rutas_alumno_restringidos(driver):
    login_as(driver, *ESTUDIANTE_USER)
    rutas_menu = [b.get_attribute("routerlink") for b in driver.find_elements(By.CSS_SELECTOR, "#primary-navigation button.menu-link")]
    assert rutas_menu == ["/alumno", "/explorar-grupos", "/asistencia"], f"Menú inesperado para alumno: {rutas_menu}"
    driver.get(f"{BASE_URL}/usuarios")
    WebDriverWait(driver, 10).until(lambda d: "/usuarios" not in d.current_url)
    assert "/usuarios" not in driver.current_url


def test_tc0008_menu_y_rutas_docente_restringidos(driver):
    # Garantizar en /usuarios que docente@uniempresarial.edu.co tenga el rol profesor (2)
    login_as(driver, *ADMIN_USER)
    click_menu_link(driver, "/usuarios")
    wait = WebDriverWait(driver, 10)
    search = wait.until(EC.visibility_of_element_located((By.ID, "usuario-search")))
    search.send_keys("docente@uniempresarial.edu.co")
    fila = wait.until(EC.visibility_of_element_located((By.XPATH, "//tr[contains(@class,'usuario-row')][contains(., 'docente@uniempresarial.edu.co')]")))
    if "profesor" not in fila.text.lower():
        js_click(driver, fila)
        js_click(driver, wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.selected-actions button.btn-outline-primary"))))
        role_sel = wait.until(EC.visibility_of_element_located((By.ID, "edit-roleId")))
        Select(role_sel).select_by_value("2")
        js_click(driver, driver.find_element(By.CSS_SELECTOR, "form.edit-form button.add-button[type='submit']"))
        wait.until(lambda d: "profesor" in d.find_element(By.XPATH, "//tr[contains(@class,'usuario-row')][contains(., 'docente@uniempresarial.edu.co')]").text.lower())

    # Iniciar sesión como profesor y validar menú y bloqueo de /usuarios
    login_as(driver, *DOCENTE_USER)
    rutas_menu = [b.get_attribute("routerlink") for b in driver.find_elements(By.CSS_SELECTOR, "#primary-navigation button.menu-link")]
    assert rutas_menu == ["/grupos", "/sesiones", "/asistencia"], f"Menú inesperado para docente: {rutas_menu}"
    driver.get(f"{BASE_URL}/usuarios")
    WebDriverWait(driver, 10).until(lambda d: "/usuarios" not in d.current_url)
    assert "/usuarios" not in driver.current_url


def test_tc0009_menu_admin_completo(driver):
    login_as(driver, *ADMIN_USER)
    rutas_menu = [b.get_attribute("routerlink") for b in driver.find_elements(By.CSS_SELECTOR, "#primary-navigation button.menu-link")]
    for esperada in ["/usuarios", "/promociones", "/asignar-alumno", "/grupos", "/sesiones", "/asistencia"]:
        assert esperada in rutas_menu, f"Falta {esperada} en el menú de Admin"
