# blog-cms-api

API única del CMS de tu blog **y** tu landing (FastAPI + SQLite). Un solo servidor, una sola base de datos y dos módulos:

| Módulo | Archivo | Administra |
|---|---|---|
| Blog | `app/blog.py` | Artículos (crear, editar, publicar, despublicar, eliminar) y categorías |
| Landing | `app/landing.py` | Proyectos, eventos y certificaciones |

El CMS **no sirve contenido a los visitantes**: administra el contenido y regenera los archivos de datos de tus sitios
(`posts.js` para el blog y `landing-data.js` para la landing).

## 1. Instalación (una sola vez)

Requisito: Python 3.10 o superior (`python --version`). En Windows, al instalarlo, marca "Add Python to PATH".

Desde la terminal de VS Code, con la carpeta del proyecto abierta:

```
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell. En CMD: .venv\Scripts\activate
source .venv/bin/activate         # Linux / macOS
python -m pip install -r requirements.txt
python seed.py                    # carga el contenido actual de tu blog y tu landing (se puede repetir sin duplicar)
```

Si PowerShell dice que la ejecución de scripts está deshabilitada:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y repite el paso de activar.
Sabes que el entorno está activo cuando la línea de la terminal empieza con `(.venv)`.

**Alternativa sin pasos manuales:** `iniciar-cms.bat` (Windows) o `iniciar-cms.sh` (Linux / macOS) hacen todo esto por ti
con doble clic, incluida la creación del `.env` la primera vez.

## 2. Conectarla con tus sitios (archivo `.env`)

1. Copia `.env.example` con el nombre `.env`.
2. Escribe las rutas de tu computadora, una por línea y entre comillas simples:

```
BLOG_DB_PATH='C:\Users\Tu\Documents\blog-cms-api\blog_cms.db'
POSTS_JS_PATH='C:\Users\Tu\Documents\Blog\posts.js'
LANDING_JS_PATH='C:\Users\Tu\Documents\Landing-Page\landing-data.js'
```

3. Comprueba que se leyeron bien (debe imprimir tus tres rutas):

```
python -c "from app import config; print(config.db_path()); print(config.posts_js_path()); print(config.landing_js_path())"
```

**Haz una copia de tu `posts.js` antes**: el CMS lo sobrescribe en cada cambio de un artículo publicado.
Cada módulo regenera solo su archivo. Lo oculto o en borrador nunca aparece en los archivos generados.
El `.env` se lee al iniciar: si lo cambias, reinicia la API (`--reload` solo vigila los archivos `.py`).

Una variable definida en la terminal (`$env:POSTS_JS_PATH="..."`) tiene prioridad sobre el `.env`.

| Variable | Para qué sirve | Por defecto |
|---|---|---|
| `BLOG_DB_PATH` | Ruta del archivo SQLite | `blog_cms.db` |
| `POSTS_JS_PATH` | Dónde escribir el `posts.js` del blog | no se genera |
| `LANDING_JS_PATH` | Dónde escribir el `landing-data.js` de la landing | no se genera |
| `PIPELINE_WEBHOOK_URL` | URL a la que avisar de cada cambio (`{"event":"content_changed","module":"blog"\|"landing"}`) | no se avisa |
| `PIPELINE_TIMEOUT_SEC` | Espera máxima del aviso; si se excede, responde 202 y reintenta en segundo plano | `10` |
| `CORS_ORIGINS` | Orígenes permitidos para el panel (separados por coma) | `*` |

### Regenerar los archivos a mano

Si los archivos de tus sitios quedaron desactualizados (por ejemplo, antes de configurar el `.env`), con el entorno activo:

```
python -c "from app import config, pipeline; from app.db import connect; c=connect(); pipeline.write_posts_js(c, config.posts_js_path()); pipeline.write_landing_js(c, config.landing_js_path()); c.close(); print('listo')"
```

### Formato de `landing-data.js`

```js
const LANDING = {
  "proyectos":       [ { "titulo", "descripcion", "tecnologias": [...] } ],
  "eventos":         [ { "etiqueta", "titulo", "descripcion", "imagen", "alt" } ],
  "certificaciones": [ { "nombre", "institucion", "anio" } ]
};
```

Los elementos salen en el orden de `position` (menor primero). Para que la landing los dibuje necesita
`landing-render.js` y un `index.html` que lea `LANDING` (ver el paquete `landing-cambios`).

## 3. Ejecutar (cada vez que vuelvas)

Al cerrar VS Code o la terminal se apaga el servidor; el entorno `.venv` y tus datos no se borran.

1. Abre la carpeta del proyecto y una terminal nueva.
2. Si la línea no empieza con `(.venv)`, actívalo de nuevo (la línea `Activate.ps1` de la sección 1).
3. Inicia la API:

```
python -m uvicorn app.main:app --reload
```

- Documentación interactiva (Swagger): http://localhost:8000/docs
- Estado del servicio: http://localhost:8000/health
- Para apagarla: `Ctrl + C`.
- Tus datos viven en `blog_cms.db`. Cópialo de vez en cuando como respaldo.

## 4. Endpoints

### Blog (`/api/v1`)

| Método y ruta | Acción en el CMS | Respuesta |
|---|---|---|
| `POST /articles` | Guardar borrador (nuevo) | 201 |
| `GET /articles` | Lista (`?q`, `?category`, `?status`, `?cursor`, `?limit`) | 200 |
| `GET /articles/{article_id}` | Abrir "Editar" | 200 |
| `PUT /articles/{article_id}` | Guardar cambios | 200 / 202 |
| `POST /articles/{article_id}/publish` | Publicar | 200 / 202 |
| `POST /articles/{article_id}/unpublish` | Quitar del blog (vuelve a BORRADOR) | 200 / 202 |
| `DELETE /articles/{article_id}?confirm=true` | Eliminar, tras la confirmación | 204 |
| `GET /categories` | Lista de categorías | 200 |
| `GET /published-snapshot` | Lo consume el pipeline | 200 |

El `article_id` es el código largo (como `01a18578-9ae6-...`), no el `slug`.
Para eliminar hay que enviar `confirm=true`; si no, responde 422. Al borrar bien, la respuesta es 204 y no trae texto.

### Landing (`/api/v1/landing`): mismas 6 rutas para cada tipo

Tipos: `projects`, `events`, `certifications`.

| Método y ruta | Acción en el CMS | Respuesta |
|---|---|---|
| `POST /{tipo}` | Nuevo elemento | 201 / 202 |
| `GET /{tipo}` | Lista (`?visible=true\|false`) | 200 |
| `GET /{tipo}/{id}` | Abrir "Editar" | 200 |
| `PUT /{tipo}/{id}` | Guardar cambios | 200 / 202 |
| `PATCH /{tipo}/{id}/visibility` | Mostrar u ocultar (`{"visible": false}`) | 200 / 202 |
| `DELETE /{tipo}/{id}?confirm=true` | Eliminar, tras la confirmación | 204 |
| `GET /published-snapshot` | Todo lo visible, para el pipeline | 200 |

Campos de cada tipo:

| Tipo | Campos | Reglas |
|---|---|---|
| `projects` | `title`, `description`, `technologies` (lista) | descripción de 20 a 400 caracteres; 1 a 10 tecnologías |
| `events` | `tag`, `title`, `description`, `image`, `alt_text` | `image` es una ruta relativa como `assets/expo.jpg` (jpg, png o webp, sin `..`); el texto alternativo es obligatorio |
| `certifications` | `name`, `institution`, `year` | año entre 1990 y 2100 |

Todos aceptan además `visible` (por defecto `true`) y `position` (si se omite, va al final).
Las imágenes **no se suben por la API**: copia el archivo a la carpeta `assets` de tu landing y escribe su ruta.

Reglas del blog: `slug` único (409), se genera desde el título si no lo envías, es inmutable tras la primera
publicación, y `published_at` no cambia al republicar. Los `POST` de crear, publicar y despublicar aceptan la cabecera
`Idempotency-Key` (repetir la misma clave durante 24 h devuelve la misma respuesta).

## 5. Probar con HTTPie

```
python -m pip install httpie
python -m httpie POST localhost:8000/api/v1/landing/certifications name="Curso de Python" institution=Coursera year:=2026
python -m httpie localhost:8000/api/v1/landing/certifications
```

En PowerShell, las direcciones con `?` van entre comillas:
`python -m httpie DELETE "localhost:8000/api/v1/articles/ID?confirm=true"`

## 6. Pruebas automáticas

```
python -m pytest -q
```

## Fuera de alcance de esta versión

Autenticación del administrador, subida de imágenes y las secciones fijas de la landing (Sobre mí, lenguajes y contacto).
Mientras no haya autenticación, no publiques esta API en internet.
