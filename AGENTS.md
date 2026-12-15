# Reglas del repositorio

API REST de AgroGestión en FastAPI, PostgreSQL 16, SQLAlchemy 2.0 y `asyncpg`: fincas y lotes, cultivos, siembras y ciclos, vivero, eventos adversos, conocimiento, asistente, noticias, mano de obra, insumos, cosechas, contabilidad, pecuario y estadísticas del administrador. Hace parte de AgroGestión junto con `agrogestion_portada` (portada web) y `campost_react` (cliente React).

## Comandos

- Instalar: `python -m pip install -e ".[dev]"` (Python 3.12).
- Correr en local: `alembic upgrade head` y `uvicorn app.main:app --host 127.0.0.1 --reload`. Datos de ejemplo en SQLite: `python -m scripts.demo`.
- Probar todo: `python -m pytest` (corre `tests/modulos`, `tests/roles`, `tests/vistas`, `tests/e2e` y `tests/test_health.py`).
- Calidad, igual que el CI: `ruff check .`, `mypy app`, `bandit -r app -ll` y `python -m scripts.exportar_contrato --verificar`. En Windows, `./scripts/verificar.ps1` corre todo junto y frena en el primer fallo.
- Entregar: `node ~/repos/herramientas/skills/git/entregar.js "tipo: descripción" --probar "python -m pytest"`.

## Reglas

- Todo en español: commits, PR, issues y mensajes de la API.
- Una funcionalidad por rama y por PR, con su issue; commits `tipo: descripción`.
- Nada de force, reset --hard, amend ni rebase sobre lo publicado; se corrige con `git revert`.
- Sin atribución a herramientas de IA en commits, PRs ni archivos. `CLAUDE.md` y `.claude/` nunca se suben.
- Archivos de código de máximo 700 líneas y casi sin comentarios.
- Todo lo nuevo entra con sus pruebas en `tests/` (por módulo, por rol y por vista); una tarea solo se cierra con las pruebas en verde y su salida pegada en el PR.
- El `.env` real no se sube. Cada variable nueva va documentada en `.env.example`; si falta un secreto (`JWT_SECRET`, `FIELD_ENCRYPTION_KEY`), la app no arranca.
- Dependencias con versión fija en `requisitos/requirements.txt`; se actualizan solo con aprobación.

## Reglas de la API

- Capas por recurso: `routers` recibe HTTP, `services` decide el negocio, `schemas` valida y `models` guarda. Nada de lógica de negocio en el router.
- Cuatro perfiles: `admin`, `agricultor`, `contador` y `experto`. El servidor asigna el rol; cada ruta nueva declara qué perfiles la usan y lleva su prueba en `tests/roles/<perfil>`.
- Cambio de esquema = migración nueva en `alembic/versions` con el siguiente número; nunca editar una ya aplicada.
- Si cambia una ruta o un esquema, se regenera el contrato del cliente móvil con `python -m scripts.exportar_contrato`; el CI falla si `docs/` quedó desactualizado.
- Datos personales según la Ley 1581 de 2012: documento del trabajador y ubicación van cifrados, el registro de peticiones no guarda encabezados, cuerpo ni query, y la política y la aceptación del tratamiento de datos salen de `/politica` y de la cuenta de cada persona.
- Las credenciales locales (`admin@demo.com`, `SEED_PASSWORD`) solo sirven en SQLite local; en producción el administrador sale de `ADMIN_EMAIL` y `ADMIN_PASSWORD`.

## Estructura

- `app/main.py`: crea la app, CORS, límites, manejo de errores y la documentación en `/docs` con panel de acceso.
- `app/core/`: configuración, base de datos, seguridad JWT, cifrado de columnas, permisos por perfil, registro en JSON y catálogos.
- `app/models/`: entidades; `entities.py` lo transaccional y el resto el dominio agrícola.
- `app/routers/`, `app/services/`, `app/schemas/`: capas por recurso.
- `app/utils/`: fechas y consulta de datos del DANE.
- `alembic/versions/`: migraciones 0001 a 0006.
- `scripts/`: `seed.py` y `datos_iniciales.py` (datos base), `bootstrap_admin.py` (admin de producción), `demo.py` y `local_*.py` (entorno local), `limpiar_vencidos.py` (tarea diaria), `exportar_contrato.py` (contrato para Flutter).
- `docs/`: contrato para el cliente móvil (`openapi.json`, `mobile_api_contract.md`, clases Dart), base de datos y colección de Postman.
- `tests/`: `modulos/`, `roles/<perfil>/`, `vistas/<pantalla>/` y `e2e/`.
- `Dockerfile`, `docker-compose.yml` y `docker-entrypoint.sh`: imagen para Coolify; al arrancar aplica migraciones, carga datos base y crea el admin.
- `scripts/iniciar_local.bat`: arranque local en Windows con doble clic.
