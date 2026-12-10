# Pruebas Automatizadas de API REST (Postman + Newman) — UNITRACK

Suite de pruebas funcionales y de seguridad de extremo a extremo para la API REST de UNITRACK (`http://localhost:4000/api`), diseñada para ejecutarse tanto por consola con **Newman** (generando reporte HTML autocontenido) como de forma visual desde **Postman Desktop**.

## 1. Requisitos de Software y Entorno
1. Servicios de UNITRACK activos:
   * Backend y base de datos operativos y accesibles por HTTP (por defecto `http://localhost:4000`).
2. Software en el equipo donde se ejecutan las pruebas:
   * Node.js 18 o superior y `npm`.
   * Newman y el generador de reportes HTML (`newman-reporter-htmlextra`).
   * *(Opcional)* Postman Desktop si se desea importar y ejecutar la colección de manera gráfica.

## 2. Requisitos de Datos Base en la Base de Datos
Para que los flujos de autenticación, RBAC, catálogos, CRUD e inscripciones funcionen sin errores de datos faltantes, la base de datos debe contar con:
1. Catálogos académicos mínimos:
   * Al menos 1 programa académico activo (`id_program = 1`).
   * Al menos 1 materia activa.
   * Los 3 roles base configurados (`1: Admin`, `2: Docente`, `3: Estudiante`).
2. Los 3 usuarios base registrados con sus roles asignados:
   * Administrativo (`user_role_id = 1`): `admin@uniempresarial.edu.co` / `Admin1234`
   * Profesor (`user_role_id = 2`): `docente@uniempresarial.edu.co` / `Docente123`
   * Estudiante (`user_role_id = 3`): `estudiante@uniempresarial.edu.co` / `Estudiante123`

## 3. Script de Creación de los 3 Usuarios Base (Requisito Inicial)
Si la base de datos está vacía o recién desplegada, ejecuta uno de los siguientes scripts (con el backend activo en `http://localhost:4000`) para registrar los 3 usuarios requeridos:

* Ejecución directa con Python (multiplataforma):
  `python -c "import urllib.request, json; users=[{'user_first_name':'Admin','user_last_name':'UNITRACK','user_email':'admin@uniempresarial.edu.co','user_mobile_phone':'3000000001','user_password':'Admin1234','user_role_id':1,'user_program_id':1,'user_status_id':1},{'user_first_name':'Docente','user_last_name':'Prueba','user_email':'docente@uniempresarial.edu.co','user_mobile_phone':'3000000002','user_password':'Docente123','user_role_id':2,'user_program_id':1,'user_status_id':1},{'user_first_name':'Estudiante','user_last_name':'Prueba','user_email':'estudiante@uniempresarial.edu.co','user_mobile_phone':'3000000003','user_password':'Estudiante123','user_role_id':3,'user_program_id':1,'user_status_id':1}]; [print(u['user_email'], urllib.request.urlopen(urllib.request.Request('http://localhost:4000/api/users', data=json.dumps(u).encode(), headers={'Content-Type':'application/json'}, method='POST')).status) for u in users]"`

* Ejecución con PowerShell (Windows):
  `$usuarios = @(@{user_first_name="Admin";user_last_name="UNITRACK";user_email="admin@uniempresarial.edu.co";user_mobile_phone="3000000001";user_password="Admin1234";user_role_id=1;user_program_id=1;user_status_id=1},@{user_first_name="Docente";user_last_name="Prueba";user_email="docente@uniempresarial.edu.co";user_mobile_phone="3000000002";user_password="Docente123";user_role_id=2;user_program_id=1;user_status_id=1},@{user_first_name="Estudiante";user_last_name="Prueba";user_email="estudiante@uniempresarial.edu.co";user_mobile_phone="3000000003";user_password="Estudiante123";user_role_id=3;user_program_id=1;user_status_id=1}); foreach ($u in $usuarios) { Invoke-RestMethod -Uri "http://localhost:4000/api/users" -Method POST -ContentType "application/json" -Body ($u | ConvertTo-Json) }`

## 4. Instalación de Newman (Una Sola Vez)
* Instalación global (Windows PowerShell / Linux / macOS):
  1. `npm install -g newman newman-reporter-htmlextra`
  2. Verificar instalación: `newman -v`

* Ejecución sin instalación global (usando `npx`):
  `npx --yes -p newman -p newman-reporter-htmlextra newman run UNITRACK_API_E2E.postman_collection.json -e UNITRACK_Local.postman_environment.json -r "cli,htmlextra" --reporter-htmlextra-export reporte_postman_unitrack.html`

## 5. Comandos de Ejecución y Generación de Reporte HTML
(Ejecutar desde la carpeta `test_postman`)

* Ejecutar toda la colección (28 peticiones / 36 aserciones) y generar reporte HTML autocontenido (Windows PowerShell):
  `newman run UNITRACK_API_E2E.postman_collection.json -e UNITRACK_Local.postman_environment.json -r "cli,htmlextra" --reporter-htmlextra-export reporte_postman_unitrack.html`
* Ejecutar toda la colección y generar reporte HTML autocontenido (Linux / macOS):
  `newman run UNITRACK_API_E2E.postman_collection.json -e UNITRACK_Local.postman_environment.json -r cli,htmlextra --reporter-htmlextra-export reporte_postman_unitrack.html`
* Abrir el reporte HTML generado (Windows PowerShell):
  `Invoke-Item .\reporte_postman_unitrack.html`
* Ejecutar apuntando a otro puerto o servidor remoto (ej. `http://localhost:5000`):
  `newman run UNITRACK_API_E2E.postman_collection.json -e UNITRACK_Local.postman_environment.json --env-var "base_url=http://localhost:5000" -r "cli,htmlextra" --reporter-htmlextra-export reporte_postman_unitrack.html`
* Detenerse en el primer fallo para depuración:
  `newman run UNITRACK_API_E2E.postman_collection.json -e UNITRACK_Local.postman_environment.json --bail`

## 6. Comandos por Carpeta o Módulo de Pruebas
(Nota: Las carpetas `04`, `05` y `06` dependen de los tokens y catálogos capturados en `01` y `03`, por lo que se recomienda correr la suite completa cuando se prueben flujos encadenados).

* Ejecutar solo Autenticación y Usuarios:
  `newman run UNITRACK_API_E2E.postman_collection.json -e UNITRACK_Local.postman_environment.json --folder "01. Autenticación y Usuarios"`
* Ejecutar solo Catálogos Base:
  `newman run UNITRACK_API_E2E.postman_collection.json -e UNITRACK_Local.postman_environment.json --folder "03. Catálogos Base"`
* Ejecutar Autenticación + Seguridad y RBAC:
  `newman run UNITRACK_API_E2E.postman_collection.json -e UNITRACK_Local.postman_environment.json --folder "01. Autenticación y Usuarios" --folder "02. Seguridad y RBAC"`

## 7. Ejecución Visual desde Postman Desktop (Opcional)
1. Abrir **Postman Desktop** y hacer clic en **Import**.
2. Seleccionar ambos archivos de la carpeta `test_postman/`:
   * `UNITRACK_API_E2E.postman_collection.json`
   * `UNITRACK_Local.postman_environment.json`
3. En el selector superior derecho de entornos, elegir **`UNITRACK - Entorno Local`**.
4. Hacer clic en los tres puntos (`...`) de la colección **`UNITRACK - Suite Automatizada API E2E`** > **Run collection** > **Run UNITRACK - Suite Automatizada API E2E**.

## 8. Control de Versiones (Git)
* La colección incluye la carpeta `06. Limpieza de Datos de Prueba` para eliminar automáticamente los registros temporales creados durante la corrida.
* Las pruebas operan externamente vía HTTP sobre `base_url`, por lo que no requieren modificar `Dockerfile`, `docker-compose.yml` ni el código del backend.
