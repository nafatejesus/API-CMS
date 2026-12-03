import re

import pytest

from app import pipeline
from app.utils import uuid7

ART = {
    "title": "Entendiendo async/await de una vez por todas",
    "category": "JavaScript",
    "display_date": "2025-06-05",
    "summary": "Promesas, asincronía y manejo de errores explicados con ejemplos sencillos.",
    "body": "`async/await` es una forma más legible.\n\n## Errores\n\nUsa `try/catch`.",
}


def crear(client, **cambios):
    r = client.post("/api/v1/articles", json={**ART, **cambios})
    assert r.status_code == 201, r.text
    return r.json()


# ---- utilidades
def test_uuid7_formato():
    u = uuid7()
    assert re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", u)


# ---- 1. creación
def test_crear_borrador_genera_slug(client):
    a = crear(client)
    assert a["status"] == "BORRADOR"
    assert a["slug"] == "entendiendo-async-await-de-una-vez-por-todas"


def test_crear_slug_duplicado_409(client):
    crear(client, slug="mi-articulo")
    r = client.post("/api/v1/articles", json={**ART, "slug": "mi-articulo"})
    assert r.status_code == 409


@pytest.mark.parametrize("campo,valor", [("title", "abc"), ("summary", "corto"), ("category", "x"),
                                           ("body", ""), ("slug", "Mal Slug"), ("display_date", "18/06/2025")])
def test_crear_validaciones_422(client, campo, valor):
    r = client.post("/api/v1/articles", json={**ART, campo: valor})
    assert r.status_code == 422


def test_crear_idempotente(client):
    h = {"Idempotency-Key": "clave-123"}
    r1 = client.post("/api/v1/articles", json=ART, headers=h)
    r2 = client.post("/api/v1/articles", json=ART, headers=h)
    assert r1.status_code == r2.status_code == 201
    assert r1.json() == r2.json()
    assert len(client.get("/api/v1/articles").json()["items"]) == 1


# ---- 2 y 3. listado y obtención
def test_listado_orden_filtros_y_paginacion(client):
    for i, (fecha, cat) in enumerate([("2025-06-01", "CSS"), ("2025-06-03", "HTML"), ("2025-06-02", "CSS")]):
        crear(client, title=f"Artículo número {i} del blog", display_date=fecha, category=cat)
    items = client.get("/api/v1/articles").json()["items"]
    assert [x["display_date"] for x in items] == ["2025-06-03", "2025-06-02", "2025-06-01"]

    css = client.get("/api/v1/articles", params={"category": "css"}).json()["items"]
    assert len(css) == 2
    assert len(client.get("/api/v1/articles", params={"q": "número 1"}).json()["items"]) == 1
    assert client.get("/api/v1/articles", params={"status": "PUBLICADO"}).json()["items"] == []

    p1 = client.get("/api/v1/articles", params={"limit": 2}).json()
    assert len(p1["items"]) == 2 and p1["next_cursor"]
    p2 = client.get("/api/v1/articles", params={"limit": 2, "cursor": p1["next_cursor"]}).json()
    assert len(p2["items"]) == 1 and p2["next_cursor"] is None
    assert client.get("/api/v1/articles", params={"cursor": "basura"}).status_code == 422


def test_obtener_y_404(client):
    a = crear(client)
    r = client.get(f"/api/v1/articles/{a['article_id']}")
    assert r.status_code == 200 and r.json()["body"] == ART["body"] and r.json()["published_at"] is None
    assert client.get("/api/v1/articles/no-existe").status_code == 404


# ---- 4. edición
def test_editar_borrador_puede_cambiar_slug(client):
    a = crear(client)
    r = client.put(f"/api/v1/articles/{a['article_id']}", json={**ART, "title": "Título nuevo del artículo", "slug": "slug-nuevo"})
    assert r.status_code == 200 and r.json()["recompilation_triggered"] is False
    assert client.get(f"/api/v1/articles/{a['article_id']}").json()["slug"] == "slug-nuevo"


def test_editar_slug_de_otro_409_y_slug_inmutable_tras_publicar(client):
    a = crear(client)
    b = crear(client, title="Otro artículo distinto", slug="otro-articulo")
    assert client.put(f"/api/v1/articles/{a['article_id']}", json={**ART, "slug": "otro-articulo"}).status_code == 409
    client.post(f"/api/v1/articles/{b['article_id']}/publish")
    client.post(f"/api/v1/articles/{b['article_id']}/unpublish")  # vuelve a BORRADOR pero ya tuvo published_at
    r = client.put(f"/api/v1/articles/{b['article_id']}", json={**ART, "title": "Otro artículo distinto", "slug": "cambiado"})
    assert r.status_code == 409


def test_editar_inexistente_404(client):
    assert client.put("/api/v1/articles/xxx", json=ART).status_code == 404


# ---- 5 y 6. publicar / despublicar
def test_publicar_despublicar_y_published_at_estable(client):
    a = crear(client)
    aid = a["article_id"]
    p1 = client.post(f"/api/v1/articles/{aid}/publish")
    assert p1.status_code == 200 and p1.json()["status"] == "PUBLICADO"
    assert client.post(f"/api/v1/articles/{aid}/publish").status_code == 409

    assert client.post(f"/api/v1/articles/{aid}/unpublish").json()["status"] == "BORRADOR"
    assert client.post(f"/api/v1/articles/{aid}/unpublish").status_code == 409

    p2 = client.post(f"/api/v1/articles/{aid}/publish")
    assert p2.json()["published_at"] == p1.json()["published_at"]
    assert client.post("/api/v1/articles/xxx/publish").status_code == 404


def test_publicar_idempotente(client):
    aid = crear(client)["article_id"]
    h = {"Idempotency-Key": "pub-1"}
    r1 = client.post(f"/api/v1/articles/{aid}/publish", headers=h)
    r2 = client.post(f"/api/v1/articles/{aid}/publish", headers=h)
    assert r1.status_code == r2.status_code == 200 and r1.json() == r2.json()


# ---- 7. eliminación
def test_eliminar_requiere_confirmacion(client):
    aid = crear(client)["article_id"]
    assert client.delete(f"/api/v1/articles/{aid}").status_code == 422
    assert client.delete(f"/api/v1/articles/{aid}", params={"confirm": "true"}).status_code == 204
    assert client.get(f"/api/v1/articles/{aid}").status_code == 404
    assert client.delete(f"/api/v1/articles/{aid}", params={"confirm": "true"}).status_code == 404


# ---- 8 y 9. categorías e instantánea
def test_categorias(client):
    crear(client, title="Artículo uno del blog", category="CSS")
    crear(client, title="Artículo dos del blog", category="CSS")
    crear(client, title="Artículo tres del blog", category="HTML")
    items = client.get("/api/v1/categories").json()["items"]
    assert items == [{"name": "CSS", "articles_count": 2}, {"name": "HTML", "articles_count": 1}]


def test_instantanea_solo_publicados_ordenados(client):
    a = crear(client, title="Artículo viejo del blog", display_date="2025-01-01")
    b = crear(client, title="Artículo nuevo del blog", display_date="2025-09-01")
    crear(client, title="Artículo borrador del blog")
    for x in (a, b):
        client.post(f"/api/v1/articles/{x['article_id']}/publish")
    snap = client.get("/api/v1/published-snapshot").json()
    assert [i["display_date"] for i in snap["items"]] == ["2025-09-01", "2025-01-01"]
    assert re.fullmatch(r"[0-9a-f-]{36}", snap["snapshot_id"]) and snap["generated_at"].endswith("Z")


# ---- pipeline
def test_genera_posts_js_al_publicar(client, tmp_path, monkeypatch):
    destino = tmp_path / "posts.js"
    monkeypatch.setenv("POSTS_JS_PATH", str(destino))
    aid = crear(client, slug="async-await")["article_id"]
    assert not destino.exists()  # un borrador no genera nada

    r = client.post(f"/api/v1/articles/{aid}/publish")
    assert r.json()["recompilation_triggered"] is True
    js = destino.read_text(encoding="utf-8")
    assert "const POSTS = [" in js and 'id: "async-await"' in js and 'cat: "JavaScript"' in js
    assert "\\n\\n## Errores" in js  # los saltos de línea quedan escapados como en tu posts.js

    client.post(f"/api/v1/articles/{aid}/unpublish")
    assert "const POSTS = [];" in destino.read_text(encoding="utf-8")


def test_202_cuando_el_pipeline_tarda(client, monkeypatch):
    aid = crear(client)["article_id"]
    monkeypatch.setattr(pipeline, "recompile", lambda conn, scope="blog": "pending")
    monkeypatch.setattr(pipeline, "retry_recompile", lambda *a, **k: None)
    r = client.post(f"/api/v1/articles/{aid}/publish")
    assert r.status_code == 202 and r.json()["recompilation_triggered"] is True


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}
