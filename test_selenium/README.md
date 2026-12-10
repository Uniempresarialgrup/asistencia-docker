# Pruebas Automatizadas E2E (Selenium + Pytest) — UNITRACK

Suite de pruebas funcionales de extremo a extremo (End-to-End) para la plataforma UNITRACK (Angular + API REST), desarrollada con Python, Selenium WebDriver y Pytest.

## 1. Requisitos de Software y Entorno
1. Servicios de UNITRACK activos:
   * Frontend desplegado y accesible por HTTP (por defecto `http://localhost:8080`).
   * Backend y base de datos operativos (`docker compose up -d` o servidores locales).
2. Software en el equipo donde se ejecutan las pruebas:
   * Python 3.10 o superior.
   * Google Chrome instalado y actualizado (Selenium Manager descarga automáticamente el `chromedriver` compatible).
3. Dependencias de Python (`requirements.txt`):
   * `selenium>=4.20.0`
   * `pytest>=8.0.0`
   * `pytest-html>=4.1.0`

## 2. Requisitos de Datos Base en la Base de Datos
Para que los flujos de autenticación, RBAC, CRUD e inscripción funcionen sin errores de datos faltantes, la base de datos debe contar con:
1. Catálogos académicos mínimos:
   * Al menos 1 programa académico activo (`id_program = 1`).
   * Al menos 1 materia activa.
   * Al menos 1 promoción activa.
   * Al menos 1 grupo activo visible en `/explorar-grupos` (requerido por `TC0014`).
2. Los 3 usuarios base con sus roles asignados:
   * Administrativo (`user_role_id = 1`): `admin@uniempresarial.edu.co` / `Admin1234`
   * Profesor (`user_role_id = 2`): `docente@uniempresarial.edu.co` / `Docente123`
   * Estudiante (`user_role_id = 3`): `estudiante@uniempresarial.edu.co` / `Estudiante123`

## 3. Script de Creación de los 3 Usuarios Base (Requisito Inicial)
Si la base de datos está vacía o recién desplegada, ejecuta uno de los siguientes scripts (con el backend activo en `http://localhost:4000`) para registrar los 3 usuarios requeridos:

* Ejecución directa con Python (multiplataforma):
  `python -c "import urllib.request, json; users=[{'user_first_name':'Admin','user_last_name':'UNITRACK','user_email':'admin@uniempresarial.edu.co','user_mobile_phone':'3000000001','user_password':'Admin1234','user_role_id':1,'user_program_id':1,'user_status_id':1},{'user_first_name':'Docente','user_last_name':'Prueba','user_email':'docente@uniempresarial.edu.co','user_mobile_phone':'3000000002','user_password':'Docente123','user_role_id':2,'user_program_id':1,'user_status_id':1},{'user_first_name':'Estudiante','user_last_name':'Prueba','user_email':'estudiante@uniempresarial.edu.co','user_mobile_phone':'3000000003','user_password':'Estudiante123','user_role_id':3,'user_program_id':1,'user_status_id':1}]; [print(u['user_email'], urllib.request.urlopen(urllib.request.Request('http://localhost:4000/api/users', data=json.dumps(u).encode(), headers={'Content-Type':'application/json'}, method='POST')).status) for u in users]"`

* Ejecución con PowerShell (Windows):
  `$usuarios = @(@{user_first_name="Admin";user_last_name="UNITRACK";user_email="admin@uniempresarial.edu.co";user_mobile_phone="3000000001";user_password="Admin1234";user_role_id=1;user_program_id=1;user_status_id=1},@{user_first_name="Docente";user_last_name="Prueba";user_email="docente@uniempresarial.edu.co";user_mobile_phone="3000000002";user_password="Docente123";user_role_id=2;user_program_id=1;user_status_id=1},@{user_first_name="Estudiante";user_last_name="Prueba";user_email="estudiante@uniempresarial.edu.co";user_mobile_phone="3000000003";user_password="Estudiante123";user_role_id=3;user_program_id=1;user_status_id=1}); foreach ($u in $usuarios) { Invoke-RestMethod -Uri "http://localhost:4000/api/users" -Method POST -ContentType "application/json" -Body ($u | ConvertTo-Json) }`

## 4. Instalación y Activación del Entorno Virtual
* Windows (PowerShell):
  1. `cd test_selenium`
  2. `python -m venv venv`
  3. `.\venv\Scripts\Activate.ps1`
  4. `pip install -r requirements.txt`
* Linux / macOS (Bash):
  1. `cd test_selenium`
  2. `python3 -m venv venv`
  3. `source venv/bin/activate`
  4. `pip install -r requirements.txt`

## 5. Comandos de Ejecución y Generación de Reporte HTML
(Ejecutar desde la carpeta `test_selenium` con el entorno virtual `(venv)` activado)

* Ejecutar toda la suite (16 casos) y generar reporte HTML autocontenido (Windows PowerShell):
  `$env:UNITRACK_URL="http://localhost:8080"; $env:SLOW_MO="0"; $env:HEADLESS="0"; pytest -v --html=reporte_selenium_unitrack.html --self-contained-html`
* Ejecutar toda la suite (16 casos) y generar reporte HTML autocontenido (Linux / macOS):
  `UNITRACK_URL="http://localhost:8080" SLOW_MO=0 HEADLESS=0 pytest -v --html=reporte_selenium_unitrack.html --self-contained-html`
* Abrir el reporte HTML generado (Windows PowerShell):
  `Invoke-Item .\reporte_selenium_unitrack.html`
* Ejecutar en modo demostración en cámara lenta (`SLOW_MO` en segundos) + reporte HTML:
  `$env:UNITRACK_URL="http://localhost:8080"; $env:SLOW_MO="0.5"; pytest -v --html=reporte_selenium_unitrack.html --self-contained-html`
* Ejecutar en segundo plano sin ventana de navegador (`HEADLESS`) + reporte HTML:
  `$env:UNITRACK_URL="http://localhost:8080"; $env:HEADLESS="1"; $env:SLOW_MO="0"; pytest -v --html=reporte_selenium_unitrack.html --self-contained-html`
* Ejecutar apuntando a otro puerto o servidor (ej. `http://localhost:4200`) + reporte HTML:
  `$env:UNITRACK_URL="http://localhost:4200"; $env:SLOW_MO="0"; pytest -v --html=reporte_selenium_unitrack.html --self-contained-html`
* Detenerse en el primer fallo para depuración:
  `pytest -v -x --tb=short`

## 6. Comandos por Módulo o Caso Individual
* Por módulo:
  * `pytest test_01_auth.py -v`
  * `pytest test_02_rbac.py -v`
  * `pytest test_03_flujos_admin_crud.py -v`
  * `pytest test_04_flujos_docente_y_alumno.py -v`
  * `pytest test_05_ux_accesibilidad.py -v`
* Por caso de prueba (`TC0001` – `TC0016`):
  * `pytest test_01_auth.py::test_tc0001_login_exitoso_admin_carga_menu -v`
  * `pytest test_01_auth.py::test_tc0002_login_credenciales_invalidas_muestra_alerta -v`
  * `pytest test_01_auth.py::test_tc0003_registro_nuevo_usuario_desde_boton_registrate -v`
  * `pytest test_01_auth.py::test_tc0004_login_vacio_no_envia -v`
  * `pytest test_01_auth.py::test_tc0005_cierre_sesion_desde_boton_menu -v`
  * `pytest test_02_rbac.py::test_tc0006_acceso_directo_sin_sesion_redirige_a_login -v`
  * `pytest test_02_rbac.py::test_tc0007_menu_y_rutas_alumno_restringidos -v`
  * `pytest test_02_rbac.py::test_tc0008_menu_y_rutas_docente_restringidos -v`
  * `pytest test_02_rbac.py::test_tc0009_menu_admin_completo -v`
  * `pytest test_03_flujos_admin_crud.py::test_tc0010_admin_crud_completo_grupo -v`
  * `pytest test_03_flujos_admin_crud.py::test_tc0011_admin_busqueda_y_edicion_usuario -v`
  * `pytest test_03_flujos_admin_crud.py::test_tc0012_admin_crud_promociones_y_asignar_alumno -v`
  * `pytest test_04_flujos_docente_y_alumno.py::test_tc0013_docente_crea_toma_asistencia_y_elimina_sesion -v`
  * `pytest test_04_flujos_docente_y_alumno.py::test_tc0014_alumno_explora_y_se_une_a_grupo_real -v`
  * `pytest test_05_ux_accesibilidad.py::test_tc0015_widget_accesibilidad_aumenta_texto_y_contraste -v`
  * `pytest test_05_ux_accesibilidad.py::test_tc0016_responsive_mobile_sin_desbordamiento_horizontal -v`

## 7. Control de Versiones (Git)
* Excluir `venv/` ni `.pytest_cache/` en `.gitignore` antes de hacer commit.
* Los tests operan externamente sobre `UNITRACK_URL`, por lo que no requieren modificar `Dockerfile`, `docker-compose.yml` ni `nginx.conf`.
