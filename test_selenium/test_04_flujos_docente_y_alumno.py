from datetime import date
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from conftest import DOCENTE_USER, ESTUDIANTE_USER, login_as, click_menu_link, js_click


def set_angular_input(driver, element_id: str, value: str):
    driver.execute_script("""
        const el = document.getElementById(arguments[0]);
        const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
        nativeSetter.call(el, arguments[1]);
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
    """, element_id, value)


def test_tc0013_docente_crea_toma_asistencia_y_elimina_sesion(driver):
    login_as(driver, *DOCENTE_USER)
    click_menu_link(driver, "/sesiones")
    wait = WebDriverWait(driver, 10)
    wait.until(EC.visibility_of_element_located((By.ID, "sessions-title")))

    add_btn = driver.find_element(By.CSS_SELECTOR, "button.sessions-add[routerlink='/crear-sesion']")
    js_click(driver, add_btn)
    wait.until(EC.visibility_of_element_located((By.ID, "session-date")))

    hoy = date.today().isoformat()
    set_angular_input(driver, "session-date", hoy)

    sel_grupo = driver.find_element(By.ID, "session-group")
    wait.until(lambda d: len(Select(sel_grupo).options) > 1)
    Select(sel_grupo).select_by_index(1)

    submit_btn = driver.find_element(By.CSS_SELECTOR, "form.company-form button.company-add[type='submit']")
    js_click(driver, submit_btn)

    status_msg = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p.text-success[role='status'], p.text-danger[role='alert']")))
    assert "correctamente" in status_msg.text.lower(), f"Error creando sesión: {status_msg.text}"

    click_menu_link(driver, "/sesiones")
    wait.until(lambda d: hoy in d.find_element(By.CSS_SELECTOR, "table.sessions-table").text)

    tomar_btn = driver.find_element(By.XPATH, f"//tr[contains(., '{hoy}')]//button[contains(text(), 'Tomar asistencia')]")
    js_click(driver, tomar_btn)
    wait.until(lambda d: "/crear-asistencia/" in d.current_url)
    assert "Registrar asistencia" in wait.until(EC.visibility_of_element_located((By.ID, "companies-title"))).text

    att_btns = driver.find_elements(By.CSS_SELECTOR, "button.attendance-button")
    if att_btns:
        js_click(driver, att_btns[0])
        save_att = driver.find_element(By.CSS_SELECTOR, "form.company-form button.company-add[type='submit']")
        js_click(driver, save_att)
        wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "p.text-success[role='status'], p.text-danger[role='alert']")) > 0)

    click_menu_link(driver, "/sesiones")
    del_btn = wait.until(EC.presence_of_element_located((By.XPATH, f"//tr[contains(., '{hoy}')]//button[contains(@class, 'sessions-action-delete')]")))
    js_click(driver, del_btn)


def test_tc0014_alumno_explora_y_se_une_a_grupo_real(driver):
    login_as(driver, *ESTUDIANTE_USER)
    wait = WebDriverWait(driver, 10)

    click_menu_link(driver, "/alumno")
    assert "Estudiante Prueba" in wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "section.alumno-info h2"))).text

    click_menu_link(driver, "/explorar-grupos")
    wait.until(EC.visibility_of_element_located((By.ID, "explorar-title")))
    primera_card = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "article.grupo-card")))
    codigo_real = primera_card.find_element(By.CSS_SELECTOR, "header h3").text.strip()
    assert codigo_real != "", "No se encontró código de acceso en la tarjeta del grupo"
    join_btn = primera_card.find_element(By.CSS_SELECTOR, "button.grupo-join")
    js_click(driver, join_btn)
    wait.until(lambda d: "/unirse-grupo" in d.current_url)

    wait.until(EC.visibility_of_element_located((By.ID, "codigo-acceso")))
    set_angular_input(driver, "codigo-acceso", "CODIGO-NO-EXISTE-000")
    submit_btn = driver.find_element(By.CSS_SELECTOR, "form.edit-form button[type='submit']")
    js_click(driver, submit_btn)
    err = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p.error-message[role='alert']")))
    assert "no se encontr" in err.text.lower(), f"Mensaje inesperado: {err.text}"

    set_angular_input(driver, "codigo-acceso", codigo_real)
    js_click(driver, submit_btn)
    wait.until(lambda d: codigo_real in d.find_element(By.CSS_SELECTOR, "table.grupos-table").text)

    click_menu_link(driver, "/asistencia")
    assert "Mi asistencia" in wait.until(EC.visibility_of_element_located((By.ID, "sessions-title"))).text
