# Plantaria

Plantaria es el codigo final del TFG: una app Android para registrar plantas geolocalizadas con foto, mapa, observaciones y actividad de usuario. El proyecto incluye un backend Laravel con API REST, panel web de administracion, moderacion, analitica y estimacion de recursos/CO2 del servidor.

Este repositorio contiene la parte necesaria para revisar, instalar y ejecutar el proyecto en local. No incluye dependencias generadas, credenciales privadas, builds, logs ni material auxiliar de defensa que no sea necesario para reproducir la aplicacion.

La variante Android `prod` apunta por defecto al backend local visto desde un emulador Android:

```text
http://10.0.2.2:8000/api/
```

El backend local se sirve en:

```text
API:        http://127.0.0.1:8000/api/
Admin web:  http://127.0.0.1:8000/admin
```

## Estructura

```text
android/        Cliente Android Kotlin + Jetpack Compose + MapLibre
backend/        API Laravel, Sanctum, panel admin, moderacion, analitica y tests
analytics/      Scripts Python/pandas usados por el panel de analitica
ai_lab/         Laboratorio Flask local para las demos de IA y servicios
BBDD/           Exportacion SQL demo de la base de datos para revision en GitHub
docs/           Referencia tecnica y API
scripts/        Instalacion, validacion y apoyo para probar el APK
compose.yaml    PostgreSQL/PostGIS local para desarrollo o pruebas
```

El repositorio esta pensado para GitHub, por eso se excluyen `backend/vendor/`, entornos `.venv/`, `backend/.env`, `android/local.properties`, builds Android, logs, bases locales generadas y storage publico. Todo eso se reconstruye con los scripts y gestores de dependencias indicados abajo.

## Funcionalidades

- Registro e inicio de sesion en Android contra API Laravel con tokens Sanctum.
- Mapa MapLibre con registros de plantas, marcadores, GPS, busqueda y ficha de detalle.
- Creacion de reportes con foto, coordenadas, descripcion y nombre provisional.
- Observaciones temporales sobre registros existentes.
- Perfil y actividad de usuario.
- Panel admin web para dashboard, moderacion, usuarios, flags y asistente interno.
- Bloque de recursos del servidor en `/admin`: CPU, memoria, disco, energia estimada y CO2 estimado.
- Analitica auxiliar con Python/pandas.
- Laboratorio IA local para preparar Ollama, entrenamiento JSON, MCP, agente, RAG, RAG + IA, RAG empaquetado y CSS3D. Ya incluye demos funcionales de Ollama, entrenamiento JSON, MiniSaaS MCP, IA agentica, RAG raw con ChromaDB, RAG + IA con Ollama, RAG empaquetado en Flask y visualizacion CSS3D.

## Relacion con asignaturas

### SSGG

Partes del proyecto usadas para justificar SSGG, entendida aqui como la parte de sistema de gestion de Plantaria:

- `backend/`: aplicacion Laravel, API REST, autenticacion con Sanctum, roles, permisos, panel de administracion, usuarios, moderacion, flags y actividad.
- `backend/database/migrations/` y `backend/database/seeders/`: estructura versionada de la base de datos y datos demo reproducibles.
- `BBDD/plantaria_demo.sql`: exportacion SQL reducida para que el profesor pueda revisar la base de datos desde GitHub.
- `backend/app/Models/`, `backend/app/Http/Controllers/` y `backend/app/Http/Requests/`: logica de dominio, validacion, CRUD de registros, observaciones, perfiles y endpoints admin.
- `backend/tests/`: pruebas funcionales de autenticacion, autorizacion, moderacion, registros, fotos, actividad y panel admin.
- `android/`: cliente Android que consume el sistema de gestion mediante la API.
- `docs/API.md`, `docs/REFERENCIA_TECNICA.md`, `backend/README.md`, `android/README.md` y `BBDD/README.md`: documentacion tecnica del sistema.

### Servicios y Procesos

Partes del proyecto usadas para justificar la parte de Servicios y Procesos:

- `compose.yaml`: servicio local PostgreSQL/PostGIS levantado con Docker.
- `scripts/start_local.sh`, `scripts/start_exam_stack.sh`, `scripts/start_ai_lab.sh`, `scripts/start_mobile_stack.sh` y `scripts/validate_project.sh`: arranque, coordinacion y validacion de procesos locales.
- `backend/app/Services/ServerFootprintSnapshot.php`: lectura de recursos del servidor, CPU, memoria, disco, energia estimada y CO2.
- `analytics/`: proceso auxiliar Python/pandas para generar analitica usada por el panel admin.
- `ai_lab/`: servicio Flask local con rutas independientes para Ollama, entrenamiento JSON, MCP/MiniSaaS, agente, RAG, RAG + IA, RAG empaquetado y CSS3D.
- Integracion con servicios HTTP locales: Laravel en `127.0.0.1:8000`, Flask en `127.0.0.1:5000` y Ollama en `127.0.0.1:11434`.
- `scripts/install_project.sh`: instalacion reproducible de dependencias y preparacion de backend, Android y analitica.

## Requisitos

- PHP 8.3 o superior.
- Composer.
- Node.js y npm.
- PostgreSQL con PostGIS, o Docker para levantarlo con `compose.yaml` en el puerto local `5433`.
- Python 3 con `venv`.
- JDK 17.
- Android SDK instalado para compilar APKs.
- Android Debug Bridge (`adb`) si se quiere instalar en movil fisico.

## Instalacion rapida

Desde la raiz del repositorio, el arranque local directo es:

```bash
./scripts/start_local.sh
```

Ese script levanta PostGIS, prepara Laravel, ejecuta migraciones y seeders, crea `public/storage` y deja el backend en `http://127.0.0.1:8000`.

Para reinstalar dependencias desde cero:

```bash
chmod +x scripts/install_project.sh
./scripts/install_project.sh
```

Para levantar backend y laboratorio IA con un solo comando:

```bash
./scripts/start_exam_stack.sh
```

Ese script arranca Plantaria en `http://127.0.0.1:8000`, espera a que la API responda y despues abre Plantaria AI Lab en `http://127.0.0.1:5000`.

El script instala dependencias de backend, Android y analitica:

- `composer install` en `backend/`.
- `npm ci` en `backend/`.
- crea `backend/.env` desde `backend/.env.example` si no existe.
- genera `APP_KEY` si falta.
- prepara `php artisan storage:link`.
- resuelve Gradle con `android/gradlew --version`.
- crea `analytics/.venv` e instala `analytics/requirements.txt`.

Opciones utiles:

```bash
./scripts/install_project.sh --build-android
./scripts/install_project.sh --migrate
./scripts/install_project.sh --skip-android
./scripts/install_project.sh --skip-backend
./scripts/install_project.sh --skip-analytics
```

`--migrate` requiere PostgreSQL funcionando. La plantilla `backend/.env.example` incluye credenciales demo locales; el instalador crea `backend/.env` a partir de esa plantilla si no existe:

```text
PLANTARIA_ADMIN_PASSWORD=PlantariaAdmin1
PLANTARIA_DEMO_PASSWORD=PlantariaDemo1
PLANTARIA_USER_PASSWORD=PlantariaUser1
PLANTARIA_MOD_PASSWORD=PlantariaMod1
```

Si se usa fuera de una demo local, cambia esas contrasenas antes de compartirla o desplegarla.

## Backend

Arranque local recomendado:

```bash
docker compose up -d postgis
cd backend
composer install
npm ci
cp .env.example .env
php artisan key:generate
php artisan migrate --seed
php artisan storage:link
php artisan serve --host=0.0.0.0 --port=8000
```

URLs locales:

```text
API:        http://127.0.0.1:8000/api/
Admin web:  http://127.0.0.1:8000/admin
```

Tests:

```bash
cd backend
php artisan test
```

Analitica pandas:

```bash
cd backend
php artisan plantaria:analytics:build
```

## Android

La variante principal es `prod`. Usa el nombre `Plantaria`, habilita el selector de vista de mapa y apunta a `http://10.0.2.2:8000/api/` para emulador Android.

Compilar APK `prod` debug:

```bash
cd android
./gradlew :app:assembleProdDebug
```

Salida:

```text
android/app/build/outputs/apk/prod/debug/app-prod-debug.apk
```

Instalacion por script Bash:

```bash
scripts/install_debug_apk.sh
```

En Windows/PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install_debug_apk.ps1
```

## Plantaria AI Lab

Arranque local del laboratorio IA:

```bash
./scripts/start_ai_lab.sh
```

URL:

```text
http://127.0.0.1:5000
```

La app ya incluye:

- `Ollama + modelos` en `/ollama`, con selector de modelo local, prompt, respuesta, metricas y justificacion tecnica.
- `Entrenamiento IA con JSON` en `/training`, con pares pregunta/respuesta, entrenamiento TF-IDF y comparativa antes/despues.
- `MCP / MiniSaaS` en `/mcp`, con pregunta humana, peticion estructurada, llamada a API e interpretacion.
- `IA agentica` en `/agent`, con mision, plan autonomo, llamadas a Plantaria e informe final.
- `RAG raw` en `/rag`, con chunks, embeddings locales, ChromaDB y resultados crudos.
- `RAG + IA` en `/rag-ai`, con recuperacion vectorial y respuesta final generada por Ollama.
- `RAG empaquetado` en `/rag-flask`, con interfaz para que un usuario entrene su propio RAG.
- `CSS3D` en `/css3d`, con tarjetas 3D generadas desde chunks recuperados por ChromaDB.

Los textos base y guiones de video de las demos estan separados por apartado en:

```text
ai_lab/delivery/
```

## Configuracion

El backend usa `backend/.env.example` como plantilla local:

```text
APP_URL=http://127.0.0.1:8000
DB_PORT=5433
CORS_ALLOWED_ORIGINS=http://localhost,http://127.0.0.1,http://127.0.0.1:8000,http://localhost:8000,http://localhost:3000,http://10.0.2.2:8000
```

El archivo `.env` sigue siendo local. Si algun dia se despliega fuera del ordenador, hay que cambiar `APP_URL`, credenciales de base de datos, claves y passwords de demo/admin.

## Base de datos

La base de datos real del proyecto es PostgreSQL/PostGIS. En local se levanta con
`compose.yaml` y Docker guarda los datos en un volumen persistente, no en un unico
archivo dentro del repositorio.

Para que pueda revisarse directamente desde GitHub, el repositorio incluye una
exportacion SQL demo en:

```text
BBDD/plantaria_demo.sql
```

Ese SQL contiene los datos demo por defecto del seeder: usuarios demo, registros de
plantas y observaciones iniciales. El esquema real completo esta en
`backend/database/migrations/`.

## Documentacion

- `BBDD/README.md`: explicacion rapida de donde esta la BBDD y que contiene el SQL demo.
- `docs/REFERENCIA_TECNICA.md`: arquitectura y puntos tecnicos principales.
- `docs/API.md`: endpoints principales y ejemplos de payload.
- `ai_lab/delivery/`: textos y guiones de video separados por demo IA.
- `scripts/start_local.sh`: arranque local recomendado para este repositorio.
- `ai_lab/README.md`: arranque y estructura del laboratorio IA.
- `android/README.md`: detalles del cliente Android.
- `backend/README.md`: detalles del backend.

## Validacion

Comandos principales:

```bash
./scripts/validate_project.sh
cd backend && php artisan test
cd android && ./gradlew :app:assembleProdDebug
bash -n scripts/*.sh
```

Comprobaciones concretas de esta version:

- `backend/app/Services/ServerFootprintSnapshot.php` alimenta el bloque de recursos y CO2 del dashboard.
- `backend/resources/views/admin/dashboard.blade.php` muestra recursos del servidor y CO2 estimado.
- `android/app/build.gradle.kts` configura `prod` con `http://10.0.2.2:8000/api/`.
- `android/app/src/main/java/com/plantaria/app/ui/screens/MapScreen.kt` incluye el selector de vista de mapa.

## Seguridad

- No subir `backend/.env`, `android/local.properties`, `backend/vendor/`, `backend/node_modules/`, builds Android ni storage publico.
- Las passwords de usuarios demo/admin se configuran en entorno.
- El asistente SQL admin esta limitado a lectura.
- CORS se configura por variable de entorno y en el entorno local queda acotado a origenes locales.
