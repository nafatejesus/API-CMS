# 📘 Documentación de la API — blog-cms-api

**Versión:** 2.0.0  
**Especificación:** OpenAPI / Swagger 3.1  
**Base URL:** `http://localhost:8000`  
**Documentación interactiva:** `http://localhost:8000/docs`

---

## 📋 Índice

1. [Resumen](#resumen)
2. [Autenticación](#autenticación)
3. [Códigos de respuesta HTTP](#códigos-de-respuesta-http)
4. [Paginación y filtros](#paginación-y-filtros)
5. [Endpoints — Blog](#endpoints---blog)
6. [Endpoints — Landing](#endpoints---landing)
7. [Endpoints — Sitios](#endpoints---sitios)
8. [Endpoints — Métricas (Analytics)](#endpoints---métricas-analytics)
9. [Endpoints — Imágenes](#endpoints---imágenes)
10. [Endpoints — Sistema](#endpoints---sistema)
11. [Modelos de datos](#modelos-de-datos)
12. [Ejemplos de uso](#ejemplos-de-uso)
13. [Códigos de error](#códigos-de-error)
14. [Seguridad](#seguridad)

---

## 📖 Resumen

La API única del CMS gestiona:

- **Blog:** artículos, categorías, publicación y despublicación.
- **Landing:** proyectos, eventos y certificaciones.
- **Sitios:** configuración de blogs y landings independientes.
- **Métricas:** recepción de eventos de visita, resúmenes y exportación.
- **Pipeline estático:** entrega snapshots de contenido publicado para sitios estáticos.

> ⚠️ Esta versión **no incluye autenticación ni autorización**. Úsala únicamente en tu entorno local y no la expongas a Internet sin añadir protección.

---

## 🔐 Autenticación

---

## 📝 Endpoints — Blog

### `POST /api/v1/articles`
Crear un artículo en borrador.

**Cuerpo de la solicitud:**

```json
{
  "title": "Entendiendo async/await de una vez por todas",
  "slug": "entendiendo-async-await",
  "category": "JavaScript",
  "display_date": "2025-06-05",
  "summary": "Promesas, asincronía y manejo de errores explicados con ejemplos sencillos.",
  "body": "`async/await` es una forma más legible de trabajar con promesas.\n\n## Manejo de errores\n\nUsa `try/catch`."
}
```

**Respuesta (201):**

```json
{
  "article_id": "01a18578-9ae6-4b2c-8d3e-1f2a3b4c5d6e",
  "slug": "entendiendo-async-await",
  "status": "BORRADOR",
  "updated_at": "2025-06-05T10:30:00Z"
}
```

---

### `GET /api/v1/articles`
Consultar y listar artículos.

**Parámetros de consulta:** `q`, `category`, `status`, `cursor`, `limit`

**Respuesta (200):**

```json
{
  "items": [
    {
      "article_id": "01a18578-9ae6-4b2c-8d3e-1f2a3b4c5d6e",
      "slug": "entendiendo-async-await",
      "title": "Entendiendo async/await de una vez por todas",
      "category": "JavaScript",
      "display_date": "2025-06-05",
      "status": "PUBLICADO",
      "updated_at": "2025-06-05T10:30:00Z"
    }
  ],
  "next_cursor": "eyJpZCI6IjAxYTE4NTc4LTlhZTYtNGIyYy04ZDNlLTFmMmEzYjRjNWQ2ZSJ9"
}
```

---

### `GET /api/v1/articles/{article_id}`
Obtener un artículo individual por su ID.

**Parámetro de ruta:**

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `article_id` | `string` | UUID del artículo (no es el `slug`) |

**Respuesta (200):**

```json
{
  "article_id": "01a18578-9ae6-4b2c-8d3e-1f2a3b4c5d6e",
  "slug": "entendiendo-async-await",
  "title": "Entendiendo async/await de una vez por todas",
  "category": "JavaScript",
  "display_date": "2025-06-05",
  "summary": "Promesas, asincronía y manejo de errores explicados con ejemplos sencillos.",
  "body": "`async/await` es una forma más legible de trabajar con promesas.",
  "status": "PUBLICADO",
  "created_at": "2025-06-05T10:00:00Z",
  "updated_at": "2025-06-05T10:30:00Z",
  "published_at": "2025-06-05T10:30:00Z"
}
```

---

### `PUT /api/v1/articles/{article_id}`
Editar un artículo existente.

**Cuerpo de la solicitud:** mismo esquema que `POST /api/v1/articles`

**Respuesta (200):**

```json
{
  "article_id": "01a18578-9ae6-4b2c-8d3e-1f2a3b4c5d6e",
  "status": "PUBLICADO",
  "updated_at": "2025-06-05T11:00:00Z",

---

## 🚀 Endpoints — Landing

Tipos disponibles: `projects`, `events`, `certifications`.

Ruta base: `/api/v1/landing/{tipo}`

---

### `POST /api/v1/landing/{tipo}`
Crear un elemento de landing.

**Cuerpo para `projects`:**

```json
{
  "title": "Mi Portafolio Web",
  "description": "Sitio personal desarrollado con React y FastAPI.",
  "technologies": ["React", "FastAPI", "Tailwind CSS"],
  "visible": true,
  "position": 1,
  "site_id": "sitio_123"
}
```

**Cuerpo para `events`:**

```json
{
  "tag": "congreso-2025",
  "title": "Congreso de Tecnología 2025",
  "description": "Evento anual sobre desarrollo web y mobile.",
  "image": "assets/congreso.jpg",
  "alt_text": "Foto del congreso de tecnología",
  "visible": true,
  "position": 2
}
```

**Cuerpo para `certifications`:**

```json
{
  "name": "Certificado FastAPI Avanzado",
  "institution": "Platzi",
  "year": 2025,
  "visible": true,
  "position": 3
}
```

**Respuesta (201):**

```json
{
  "project_id": "proj_abc123",
  "site_id": "sitio_123",
  "title": "Mi Portafolio Web",
  "description": "Sitio personal desarrollado con React y FastAPI.",
  "technologies": ["React", "FastAPI", "Tailwind CSS"],
  "visible": true,
  "position": 1,
  "created_at": "2025-06-05T10:00:00Z",
  "updated_at": "2025-06-05T10:00:00Z",
  "recompilation_triggered": true
}
```

---

### `GET /api/v1/landing/{tipo}`
Listar elementos de un tipo (opcional `?visible=true|false`).

**Respuesta (200):**

```json
{
  "items": [
    {
      "project_id": "proj_abc123",
      "site_id": "sitio_123",
      "title": "Mi Portafolio Web",
      "description": "...",
      "technologies": ["React", "FastAPI"],
      "visible": true,
      "position": 1,
      "created_at": "2025-06-05T10:00:00Z",
      "updated_at": "2025-06-05T10:00:00Z"
    }
  ]
}
```

---

### `GET /api/v1/landing/{tipo}/{id}`
Obtener un elemento individual.

**Respuesta (200):** mismo esquema que el elemento de salida.

---

## 🌐 Endpoints — Sitios

### `POST /api/v1/sites`
Crear un sitio (blog o landing).

**Cuerpo:**

```json
{
  "name": "Mi Portafolio",
  "type": "blog",
  "output_path": "C:\\Users\\TuUsuario\\Blog\\posts.js"
}
```

**Respuesta (201):**

```json
{
  "site_id": "sitio_123",
  "name": "Mi Portafolio",
  "type": "blog",
  "output_path": "C:\\Users\\TuUsuario\\Blog\\posts.js",
  "created_at": "2025-06-05T10:00:00Z",
  "updated_at": "2025-06-05T10:00:00Z"
}
```

---

### `GET /api/v1/sites`
Listar todos los sitios.

**Respuesta (200):** lista de objetos `SiteOut`.

---

### `GET /api/v1/sites/{site_id}`
Obtener un sitio por su ID.

**Respuesta (200):** objeto `SiteOut`.

---

### `PUT /api/v1/sites/{site_id}`
Actualizar un sitio.

**Cuerpo:** mismo esquema que `POST /api/v1/sites`.

**Respuesta (200):** objeto `SiteResult`.

---

### `DELETE /api/v1/sites/{site_id}?confirm=true`
Eliminar un sitio y todo su contenido asociado.

**Parámetro requerido:** `confirm=true`

**Respuesta (204):** Sin contenido.

---

## 📈 Endpoints — Métricas (Analytics)

### `POST /api/v1/analytics/collect`
Recibir eventos de visita de los sitios estáticos.

**Cuerpo (ejemplo):**

```json
{
  "site": "blog",
  "page": "/articulo/entendiendo-async-await",
  "referrer": "https://google.com",
  "device": "desktop",
  "browser": "chrome",
  "timestamp": "2025-06-05T10:30:00Z"
}
```

**Respuesta (202):** Evento aceptado para procesamiento.

---

### `GET /api/v1/analytics/overview`
Obtener resumen de métricas (visitas, visitantes únicos, tasa de rebote, etc.).

**Respuesta (200):**

```json
{
  "total_visits": 1250,
  "unique_visitors": 890,
  "avg_time_seconds": 145,
  "bounce_rate": 0.35,
  "top_content": [
    { "title": "Entendiendo async/await", "views": 340 }
  ],

---

## 📦 Modelos de datos

### Artículo (Blog)

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `article_id` | `string` | Sí | UUID del artículo |
| `slug` | `string` | Sí | Slug único (letras minúsculas, números y guiones) |
| `title` | `string` | Sí | Título (5-120 caracteres) |
| `category` | `string` | Sí | Categoría (2-30 caracteres) |
| `display_date` | `date` | Sí | Fecha de visualización (YYYY-MM-DD) |
| `summary` | `string` | Sí | Resumen (20-300 caracteres) |
| `body` | `string` | Sí | Contenido completo (máx. 50,000 caracteres) |
| `status` | `string` | Sí | `BORRADOR` o `PUBLICADO` |
| `created_at` | `string` | Sí | Fecha de creación ISO 8601 |
| `updated_at` | `string` | Sí | Fecha de última actualización |
| `published_at` | `string` | No | Fecha de publicación |

### Proyecto (Landing)

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `project_id` | `string` | Sí | UUID del proyecto |
| `site_id` | `string` | Sí | ID del sitio padre |
| `title` | `string` | Sí | Título (3-80 caracteres) |
| `description` | `string` | Sí | Descripción (20-400 caracteres) |
| `technologies` | `list[string]` | Sí | 1-10 tecnologías (1-30 chars c/u) |
| `visible` | `boolean` | No | Por defecto `true` |
| `position` | `integer` | No | Orden (1-999) |
| `created_at` / `updated_at` | `string` | Sí | Fechas ISO 8601 |

### Evento (Landing)

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `event_id` | `string` | Sí | UUID del evento |
| `tag` | `string` | Sí | Etiqueta (3-40 caracteres) |
| `title` | `string` | Sí | Título (5-120 caracteres) |
| `description` | `string` | Sí | Descripción (10-300 caracteres) |
| `image` | `string` | Sí | Ruta relativa (jpg, png, webp) |
| `alt_text` | `string` | Sí | Texto alternativo (accesibilidad) |
| `visible` | `boolean` | No | Por defecto `true` |
| `position` | `integer` | No | Orden (1-999) |

### Certificación (Landing)

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `certification_id` | `string` | Sí | UUID de la certificación |
| `name` | `string` | Sí | Nombre (3-120 caracteres) |
| `institution` | `string` | Sí | Institución (2-80 caracteres) |
| `year` | `integer` | Sí | Año (1990-2100) |
| `visible` | `boolean` | No | Por defecto `true` |
| `position` | `integer` | No | Orden (1-999) |

### Sitio

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `site_id` | `string` | Sí | UUID del sitio |
| `name` | `string` | Sí | Nombre (3-100 caracteres) |
| `type` | `string` | Sí | `blog` o `landing` |
| `output_path` | `string` | Sí | Ruta al archivo JS de salida |
  "traffic_sources": [

---

## 💻 Ejemplos de uso

### cURL

```bash
# Crear un artículo
curl -X POST "http://localhost:8000/api/v1/articles" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Mi primer artículo",
    "category": "Tutorial",
    "display_date": "2025-06-05",
    "summary": "Resumen del artículo",
    "body": "Contenido completo..."
  }'

# Listar artículos publicados
curl "http://localhost:8000/api/v1/articles?status=PUBLICADO"

# Publicar un artículo
curl -X POST "http://localhost:8000/api/v1/articles/{article_id}/publish"

# Eliminar un artículo
curl -X DELETE "http://localhost:8000/api/v1/articles/{article_id}?confirm=true"
```

### Python (requests)

```python
import requests

BASE_URL = "http://localhost:8000"

# Crear artículo
response = requests.post(f"{BASE_URL}/api/v1/articles", json={
    "title": "Mi artículo",
    "category": "Tutorial",
    "display_date": "2025-06-05",
    "summary": "Resumen",
    "body": "Contenido"
})
article = response.json()
print(f"Artículo creado: {article['article_id']}")

# Publicar artículo
requests.post(f"{BASE_URL}/api/v1/articles/{article['article_id']}/publish")

# Listar categorías
cats = requests.get(f"{BASE_URL}/api/v1/categories").json()
print(cats)
```

### JavaScript (fetch)

```javascript
const BASE = "http://localhost:8000";

// Crear proyecto de landing
const res = await fetch(`${BASE}/api/v1/landing/projects`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    title: "Mi Proyecto",
    description: "Descripción del proyecto",
    technologies: ["React", "Node.js"],
    visible: true,
    position: 1
  })
});
const data = await res.json();
console.log(data);
```

---

## ❌ Códigos de error

| Código | Causa típica |
|--------|--------------|
| `400` | Parámetro `confirm=true` faltante en eliminación |
| `404` | Artículo, categoría, sitio o elemento de landing no encontrado |
| `409` | Slug duplicado o conflicto de datos |
| `422` | Datos de entrada inválidos (campo faltante, tipo incorrecto, patrón no válido) |
| `500` | Error interno del servidor |

Ejemplo de error `422`:

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "title"],
      "msg": "Field required",
      "input": null
    }
  ]
}
```

---

## 🔒 Seguridad

⚠️ **Esta versión NO incluye autenticación ni autorización.**

- Cualquiera puede crear, editar o eliminar artículos y elementos de landing.
- No publiques esta API en Internet sin añadir:
  - Autenticación (JWT, API Key, OAuth2)
  - HTTPS/TLS
  - Rate limiting
  - Validación adicional de entrada

---

## 📬 Contacto y soporte

Para reportar problemas o sugerir mejoras, abre un issue en el repositorio del proyecto.

---

*Documentación generada para blog-cms-api v2.0.0*
    { "source": "google", "visits": 500 }
  ],
  "devices": [
    { "device": "desktop", "visits": 700 }
  ]
}
```

---

### `GET /api/v1/analytics/realtime`
Obtener actividad en tiempo real (visitantes activos).

**Respuesta (200):**

```json
{
  "active_visitors": 12,
  "current_pages": [
    { "page": "/", "visitors": 5 },
    { "page": "/articulo/entendiendo-async-await", "visitors": 7 }
  ]
}
```

---

### `GET /api/v1/analytics/content/{content_id}`
Obtener detalle de visitas de un contenido específico.

**Respuesta (200):**

```json
{
  "content_id": "art_123",
  "title": "Entendiendo async/await",
  "total_views": 340,
  "views_by_day": [
    { "date": "2025-06-04", "views": 45 },
    { "date": "2025-06-05", "views": 62 }
  ]
}
```

---

### `GET /api/v1/analytics/export.csv`
Exportar métricas diarias a CSV.

**Respuesta (200):** Archivo CSV descargable.

---

## 🖼️ Endpoints — Imágenes

### `POST /api/v1/images`
Subir una imagen para usar en la landing o blog.

> Las imágenes no se suben directamente por la API en esta versión. Copia el archivo a la carpeta `assets` de tu landing y referencia su ruta relativa.

---

## ⚙️ Endpoints — Sistema

### `GET /health`
Estado del servicio.

**Respuesta (200):**

```json
{ "status": "ok" }
```

---

### `GET /api/v1/system/status`
Estado de la conexión con los sitios (rutas configuradas).

**Respuesta (200):**

```json
{
  "blog_file_configured": true,
  "landing_file_configured": true,
  "webhook_configured": false,
  "images_url_prefix": "/images"
}
```

---

### `PUT /api/v1/landing/{tipo}/{id}`
Actualizar un elemento existente.

**Cuerpo:** mismo esquema de entrada (campos opcionales según necesidad).

**Respuesta (200):** objeto con `recompilation_triggered`.

---

### `PATCH /api/v1/landing/{tipo}/{id}/visibility`
Cambiar visibilidad de un elemento.

**Cuerpo:**

```json
{ "visible": false }
```

**Respuesta (200):** objeto con `recompilation_triggered`.

---

### `DELETE /api/v1/landing/{tipo}/{id}?confirm=true`
Eliminar un elemento de landing.

**Parámetro requerido:** `confirm=true`

**Respuesta (204):** Sin contenido.
  "recompilation_triggered": true
}
```

---

### `POST /api/v1/articles/{article_id}/publish`
Publicar un artículo (cambia estado a `PUBLICADO`).

**Respuesta (200):**

```json
{
  "article_id": "01a18578-9ae6-4b2c-8d3e-1f2a3b4c5d6e",
  "status": "PUBLICADO",
  "published_at": "2025-06-05T11:00:00Z",
  "recompilation_triggered": true
}
```

---

### `POST /api/v1/articles/{article_id}/unpublish`
Despublicar un artículo (vuelve a `BORRADOR`).

**Respuesta (200):**

```json
{
  "article_id": "01a18578-9ae6-4b2c-8d3e-1f2a3b4c5d6e",
  "status": "BORRADOR",
  "updated_at": "2025-06-05T11:30:00Z",
  "recompilation_triggered": true
}
```

---

### `DELETE /api/v1/articles/{article_id}?confirm=true`
Eliminación física de un artículo.

**Parámetro de consulta requerido:** `confirm=true`

**Respuesta (204):** Sin contenido.

> ⚠️ Si no envías `confirm=true`, la API responde `422`.

---

### `GET /api/v1/categories`
Listado de categorías con conteo de artículos.

**Respuesta (200):**

```json
{
  "items": [
    { "name": "JavaScript", "articles_count": 5 },
    { "name": "Python", "articles_count": 3 },
    { "name": "DevOps", "articles_count": 2 }
  ]
}
```

---

### `GET /api/v1/published-snapshot`
Snapshot de todo el contenido publicado (para el pipeline estático).

**Respuesta (200):**

```json
{
  "snapshot_id": "snap_20250605_120000",
  "generated_at": "2025-06-05T12:00:00Z",
  "items": [
    {
      "slug": "entendiendo-async-await",
      "title": "Entendiendo async/await de una vez por todas",
      "category": "JavaScript",
      "display_date": "2025-06-05",
      "summary": "...",
      "body": "..."
    }
  ]
}
```

**Esta versión no requiere autenticación.** Todos los endpoints son abiertos.

> En futuras versiones se planea añadir tokens JWT o claves de API.

---

## 📊 Códigos de respuesta HTTP

| Código | Significado |
|--------|-------------|
| `200` | Éxito |
| `201` | Creado correctamente |
| `202` | Aceptado (procesamiento en segundo plano) |
| `204` | Eliminado correctamente (sin contenido) |
| `400` | Solicitud incorrecta (validación fallida) |
| `404` | Recurso no encontrado |
| `409` | Conflicto (ej. slug duplicado) |
| `422` | Error de validación de datos de entrada |
| `500` | Error interno del servidor |

---

## 🔀 Paginación y filtros (Blog)

El listado de artículos soporta paginación por cursor y filtros opcionales:

```
GET /api/v1/articles?q=texto&category=nombre&status=PUBLICADO&cursor=abc123&limit=20
```

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `q` | `string` | Búsqueda de texto en título y resumen |
| `category` | `string` | Filtrar por nombre de categoría |
| `status` | `string` | `BORRADOR` o `PUBLICADO` |
| `cursor` | `string` | Cursor de paginación (devuelto en `next_cursor`) |
| `limit` | `integer` | Cantidad de resultados por página (máx. 100) |