import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException
from conftest import ADMIN_USER, login_as, click_menu_link, js_click


def test_tc0010_admin_crud_completo_grupo(driver):
    login_as(driver, *ADMIN_USER)
    click_menu_link(driver, "/grupos")
    wait = WebDriverWait(driver, 10)
    wait.until(EC.visibility_of_element_located((By.ID, "groups-title")))

    # 1. CREATE (POST)
    codigo_inicial = f"E2E-{int(time.time()) % 100000}"
    codigo_editado = f"{codigo_inicial}-UPD"
    js_click(driver, driver.find_element(By.CSS_SELECTOR, "section.groups-toolbar button.add-button"))
    wait.until(EC.visibility_of_element_located((By.ID, "new-code"))).send_keys(codigo_inicial)

    sel_materia = driver.find_element(By.ID, "new-subjects")
    wait.until(lambda d: len(Select(sel_materia).options) > 1)
    Select(sel_materia).select_by_index(1)

    sel_programa = driver.find_element(By.ID, "new-programs")
    wait.until(lambda d: len(Select(sel_programa).options) > 1)
    Select(sel_programa).select_by_index(1)

    sel_promo = driver.find_element(By.ID, "new-promotion")
    wait.until(lambda d: len(Select(sel_promo).options) > 1)
    Select(sel_promo).select_by_index(1)

    js_click(driver, driver.find_element(By.CSS_SELECTOR, "form.edit-form button.add-button[type='submit']"))
    wait.until(lambda d: codigo_inicial in [b.text.strip() for b in d.find_elements(By.CSS_SELECTOR, "span.group-badge")])

    # 2. READ / QR
    tarjeta = driver.find_element(By.XPATH, f"//article[contains(@class,'group-card')][.//span[text()='{codigo_inicial}']]")
    js_click(driver, tarjeta)
    qr_btn = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "button.group-qr-button")))
    js_click(driver, qr_btn)
    wait.until(EC.visibility_of_element_located((By.ID, "qr-modal-title")))
    js_click(driver, driver.find_element(By.CSS_SELECTOR, "button.qr-modal-close"))

    # 3. UPDATE (PUT)
    tarjeta = driver.find_element(By.XPATH, f"//article[contains(@class,'group-card')][.//span[text()='{codigo_inicial}']]")
    js_click(driver, tarjeta)
    edit_btn = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.selected-actions button.btn-outline-primary")))
    js_click(driver, edit_btn)
    edit_code_input = wait.until(EC.visibility_of_element_located((By.ID, "edit-code")))
    edit_code_input.clear()
    edit_code_input.send_keys(codigo_editado)
    js_click(driver, driver.find_element(By.CSS_SELECTOR, "form.edit-form button.add-button[type='submit']"))
    wait.until(lambda d: codigo_editado in [b.text.strip() for b in d.find_elements(By.CSS_SELECTOR, "span.group-badge")])

    # 4. DELETE (DELETE)
    tarjeta = driver.find_element(By.XPATH, f"//article[contains(@class,'group-card')][.//span[text()='{codigo_editado}']]")
    js_click(driver, tarjeta)
    js_click(driver, wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.selected-actions button.btn-outline-danger"))))
    js_click(driver, wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.delete-confirm button.btn-danger"))))
    wait.until(lambda d: codigo_editado not in [b.text.strip() for b in d.find_elements(By.CSS_SELECTOR, "span.group-badge")])


def test_tc0011_admin_busqueda_y_edicion_usuario(driver):
    login_as(driver, *ADMIN_USER)
    click_menu_link(driver, "/usuarios")
    wait = WebDriverWait(driver, 10)
    wait.until(EC.visibility_of_element_located((By.ID, "usuarios-title")))
    wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "tr.usuario-row")) >= 3)

    search = driver.find_element(By.ID, "usuario-search")
    search.send_keys("docente@uniempresarial.edu.co")
    filas = driver.find_elements(By.CSS_SELECTOR, "tr.usuario-row")
    assert len(filas) == 1 and "docente@uniempresarial.edu.co" in filas[0].text

    # Seleccionar fila y editar apellido (PUT)
    js_click(driver, filas[0])
    js_click(driver, wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.selected-actions button.btn-outline-primary"))))
    last_name_input = wait.until(EC.visibility_of_element_located((By.ID, "edit-lastName")))
    original_last = last_name_input.get_attribute("value")
    last_name_input.clear()
    last_name_input.send_keys("PruebaEditada")
    js_click(driver, driver.find_element(By.CSS_SELECTOR, "form.edit-form button.add-button[type='submit']"))
    wait.until(lambda d: "PruebaEditada" in d.find_element(By.CSS_SELECTOR, "table.usuarios-table").text)

    # Restaurar apellido original
    fila_editada = driver.find_element(By.XPATH, "//tr[contains(@class,'usuario-row')][contains(., 'docente@uniempresarial.edu.co')]")
    js_click(driver, fila_editada)
    js_click(driver, wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.selected-actions button.btn-outline-primary"))))
    last_name_input = wait.until(EC.visibility_of_element_located((By.ID, "edit-lastName")))
    last_name_input.clear()
    last_name_input.send_keys(original_last)
    js_click(driver, driver.find_element(By.CSS_SELECTOR, "form.edit-form button.add-button[type='submit']"))
    wait.until(lambda d: original_last in d.find_element(By.CSS_SELECTOR, "table.usuarios-table").text)


def test_tc0012_admin_crud_promociones_y_asignar_alumno(driver):
    login_as(driver, *ADMIN_USER)
    click_menu_link(driver, "/promociones")
    wait = WebDriverWait(driver, 10)
    assert "Promociones" in wait.until(EC.visibility_of_element_located((By.ID, "promotions-title"))).text

    # Crear promoción y eliminarla
    promo_name = f"P{int(time.time()) % 10000}"
    js_click(driver, driver.find_element(By.CSS_SELECTOR, "section.promotions-toolbar button.add-button"))
    wait.until(EC.visibility_of_element_located((By.ID, "new-name"))).send_keys(promo_name)
    sel_prog = driver.find_element(By.ID, "new-programs")
    wait.until(lambda d: len(Select(sel_prog).options) > 1)
    Select(sel_prog).select_by_index(1)
    js_click(driver, driver.find_element(By.CSS_SELECTOR, "form.edit-form button.add-button[type='submit']"))
    wait.until(lambda d: promo_name in [b.text.strip() for b in d.find_elements(By.CSS_SELECTOR, "span.promotion-badge")])

    card = driver.find_element(By.XPATH, f"//button[contains(@class,'promotion-card')][.//span[text()='{promo_name}']]")
    js_click(driver, card)
    js_click(driver, wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.selected-actions button.btn-outline-danger"))))
    js_click(driver, wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.delete-confirm button.btn-danger"))))
    msg = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p.action-message[role='status']"))); assert "desactivada correctamente" in msg.text.lower()

    click_menu_link(driver, "/asignar-alumno")
    assert "Asignar alumnos" in wait.until(EC.visibility_of_element_located((By.ID, "asignar-title"))).text
