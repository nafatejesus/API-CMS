import json

import pytest

from app import pipeline

B = "/api/v1/landing"

SAMPLES = {
    "projects": {
        "title": "Sitio del portafolio",
        "description": "Landing profesional con proyectos, eventos y certificaciones.",
        "technologies": ["HTML", "CSS"],
    },
    "events": {
        "tag": "Hackatón",
        "title": "Hackatón universitaria 2026",
        "description": "Competencia de 24 horas de desarrollo.",
        "image": "assets/hack.jpg",
        "alt_text": "Equipos trabajando en sus laptops durante la hackatón",
    },
    "certifications": {"name": "Curso de Python", "institution": "Coursera", "year": 2026},
}
ID_FIELD = {"projects": "project_id", "events": "event_id", "certifications": "certification_id"}
CAMBIO = {"projects": ("title", "Título nuevo del proyecto"), "events": ("tag", "Etiqueta nueva"),
          "certifications": ("year", 2027)}
TIPOS = list(SAMPLES)


def crear(client, tipo, **extra):
    r = client.post(f"{B}/{tipo}", json={**SAMPLES[tipo], **extra})
    assert r.status_code == 201, r.text
    return r.json()


@pytest.mark.parametrize("tipo", TIPOS)
def test_crear_obtener_y_404(client, tipo):
    item = crear(client, tipo)
    assert item["visible"] is True and item["position"] == 1 and item["recompilation_triggered"] is False
    r = client.get(f"{B}/{tipo}/{item[ID_FIELD[tipo]]}")
    assert r.status_code == 200 and r.json()[ID_FIELD[tipo]] == item[ID_FIELD[tipo]]
    assert client.get(f"{B}/{tipo}/no-existe").status_code == 404


@pytest.mark.parametrize("tipo", TIPOS)
def test_orden_por_posicion(client, tipo):
    a = crear(client, tipo)                   # position 1
    b = crear(client, tipo)                   # position 2
    c = crear(client, tipo, position=1)       # también 1: desempata por fecha de creación
    ids = [x[ID_FIELD[tipo]] for x in client.get(f"{B}/{tipo}").json()["items"]]
    assert ids == [a[ID_FIELD[tipo]], c[ID_FIELD[tipo]], b[ID_FIELD[tipo]]]
    assert b["position"] == 2


@pytest.mark.parametrize("tipo", TIPOS)
def test_editar(client, tipo):
    item = crear(client, tipo)
    campo, valor = CAMBIO[tipo]
    r = client.put(f"{B}/{tipo}/{item[ID_FIELD[tipo]]}", json={**SAMPLES[tipo], campo: valor, "position": 5})
    assert r.status_code == 200 and r.json()[campo] == valor and r.json()["position"] == 5
    assert client.put(f"{B}/{tipo}/xxx", json=SAMPLES[tipo]).status_code == 404


@pytest.mark.parametrize("tipo", TIPOS)
def test_visibilidad_y_filtro(client, tipo):
    item = crear(client, tipo)
    iid = item[ID_FIELD[tipo]]
    r = client.patch(f"{B}/{tipo}/{iid}/visibility", json={"visible": False})
    assert r.status_code == 200 and r.json()["visible"] is False
    assert len(client.get(f"{B}/{tipo}", params={"visible": "true"}).json()["items"]) == 0
    assert len(client.get(f"{B}/{tipo}", params={"visible": "false"}).json()["items"]) == 1
    assert client.patch(f"{B}/{tipo}/xxx/visibility", json={"visible": True}).status_code == 404
    assert client.patch(f"{B}/{tipo}/{iid}/visibility", json={"visible": "quizá"}).status_code == 422


@pytest.mark.parametrize("tipo", TIPOS)
def test_eliminar_requiere_confirmacion(client, tipo):
    iid = crear(client, tipo)[ID_FIELD[tipo]]
    assert client.delete(f"{B}/{tipo}/{iid}").status_code == 422
    assert client.delete(f"{B}/{tipo}/{iid}", params={"confirm": "true"}).status_code == 204
    assert client.get(f"{B}/{tipo}/{iid}").status_code == 404
    assert client.delete(f"{B}/{tipo}/{iid}", params={"confirm": "true"}).status_code == 404


@pytest.mark.parametrize("tipo", TIPOS)
def test_crear_idempotente(client, tipo):
    h = {"Idempotency-Key": f"clave-{tipo}"}
    r1 = client.post(f"{B}/{tipo}", json=SAMPLES[tipo], headers=h)
    r2 = client.post(f"{B}/{tipo}", json=SAMPLES[tipo], headers=h)
    assert r1.status_code == r2.status_code == 201 and r1.json() == r2.json()
    assert len(client.get(f"{B}/{tipo}").json()["items"]) == 1


# ---- validaciones
@pytest.mark.parametrize("tipo,cambio", [
    ("projects", {"technologies": []}),
    ("projects", {"technologies": ["  "]}),
    ("projects", {"description": "muy corta"}),
    ("events", {"image": "../secreto.jpg"}),
    ("events", {"image": "/etc/passwd.jpg"}),
    ("events", {"image": "assets/archivo.exe"}),
    ("events", {"alt_text": "corto"}),
    ("certifications", {"year": 1980}),
    ("certifications", {"year": "dos mil"}),
    ("certifications", {"institution": "x"}),
])
def test_validaciones_422(client, tipo, cambio):
    assert client.post(f"{B}/{tipo}", json={**SAMPLES[tipo], **cambio}).status_code == 422


def test_imagen_acepta_mayusculas_y_subcarpetas(client):
    r = client.post(f"{B}/events", json={**SAMPLES["events"], "image": "assets/eventos/Foto-1.JPG"})
    assert r.status_code == 201


def test_tecnologias_se_guardan_como_lista(client):
    p = crear(client, "projects", technologies=["Arduino", " Python ", "JavaScript"])
    assert p["technologies"] == ["Arduino", "Python", "JavaScript"]
    assert client.get(f"{B}/projects/{p['project_id']}").json()["technologies"] == ["Arduino", "Python", "JavaScript"]


# ---- instantánea y pipeline
def test_instantanea_solo_visibles_en_orden(client):
    crear(client, "projects", title="Segundo proyecto visible", position=2)
    crear(client, "projects", title="Primer proyecto visible", position=1)
    crear(client, "projects", title="Proyecto oculto del sitio", visible=False)
    crear(client, "events")
    crear(client, "certifications")
    snap = client.get(f"{B}/published-snapshot").json()
    assert [p["title"] for p in snap["projects"]] == ["Primer proyecto visible", "Segundo proyecto visible"]
    assert len(snap["events"]) == 1 and len(snap["certifications"]) == 1
    assert snap["snapshot_id"] and snap["generated_at"].endswith("Z")


def test_genera_landing_data_js(client, tmp_path, monkeypatch):
    destino = tmp_path / "landing-data.js"
    monkeypatch.setenv("LANDING_JS_PATH", str(destino))

    oculto = crear(client, "projects", title="Proyecto oculto del sitio", visible=False)
    assert not destino.exists()  # lo oculto no genera nada

    r = client.post(f"{B}/projects", json={**SAMPLES["projects"]})
    assert r.json()["recompilation_triggered"] is True
    js = destino.read_text(encoding="utf-8")
    assert js.startswith("//") and "const LANDING = " in js
    datos = json.loads(js[js.index("{"): js.rindex("}") + 1])
    assert datos["proyectos"] == [{"titulo": "Sitio del portafolio",
                                   "descripcion": SAMPLES["projects"]["description"],
                                   "tecnologias": ["HTML", "CSS"]}]
    assert datos["eventos"] == [] and datos["certificaciones"] == []

    # mostrar el oculto lo agrega; ocultar el otro lo quita
    client.patch(f"{B}/projects/{oculto['project_id']}/visibility", json={"visible": True})
    js = destino.read_text(encoding="utf-8")
    assert "Proyecto oculto del sitio" in js
    client.patch(f"{B}/projects/{r.json()['project_id']}/visibility", json={"visible": False})
    assert "Sitio del portafolio" not in destino.read_text(encoding="utf-8")


def test_visibilidad_sin_cambio_no_regenera(client, tmp_path, monkeypatch):
    destino = tmp_path / "landing-data.js"
    monkeypatch.setenv("LANDING_JS_PATH", str(destino))
    item = crear(client, "certifications")
    destino.unlink()
    r = client.patch(f"{B}/certifications/{item['certification_id']}/visibility", json={"visible": True})
    assert r.json()["recompilation_triggered"] is False and not destino.exists()


def test_eliminar_visible_regenera(client, tmp_path, monkeypatch):
    destino = tmp_path / "landing-data.js"
    monkeypatch.setenv("LANDING_JS_PATH", str(destino))
    iid = crear(client, "certifications")["certification_id"]
    assert "Curso de Python" in destino.read_text(encoding="utf-8")
    client.delete(f"{B}/certifications/{iid}", params={"confirm": "true"})  # el aviso corre en segundo plano
    assert "Curso de Python" not in destino.read_text(encoding="utf-8")


def test_blog_y_landing_regeneran_cada_uno_su_archivo(client, tmp_path, monkeypatch):
    posts, landing = tmp_path / "posts.js", tmp_path / "landing-data.js"
    monkeypatch.setenv("POSTS_JS_PATH", str(posts))
    monkeypatch.setenv("LANDING_JS_PATH", str(landing))

    crear(client, "projects")
    assert landing.exists() and not posts.exists()

    art = {"title": "Artículo de prueba del CMS", "category": "Blog", "display_date": "2025-06-05",
           "summary": "Resumen suficientemente largo para validar.", "body": "Cuerpo del artículo."}
    aid = client.post("/api/v1/articles", json=art).json()["article_id"]
    client.post(f"/api/v1/articles/{aid}/publish")
    assert posts.exists() and "Artículo de prueba del CMS" in posts.read_text(encoding="utf-8")
    assert "Artículo de prueba del CMS" not in landing.read_text(encoding="utf-8")


def test_202_en_landing_cuando_el_pipeline_tarda(client, monkeypatch):
    monkeypatch.setattr(pipeline, "recompile", lambda conn, scope="blog": "pending")
    monkeypatch.setattr(pipeline, "retry_recompile", lambda *a, **k: None)
    r = client.post(f"{B}/projects", json=SAMPLES["projects"])
    assert r.status_code == 202 and r.json()["recompilation_triggered"] is True


def test_seed_carga_contenido_real_sin_duplicar(tmp_path, monkeypatch):
    import seed
    from app.db import connect, init_db

    monkeypatch.setenv("BLOG_DB_PATH", str(tmp_path / "seed.db"))
    for _ in range(2):  # dos veces: no debe duplicar
        init_db()
        conn = connect()
        seed.cargar_articulos(conn)
        seed.cargar_landing(conn)
        conn.commit()
        conn.close()
    conn = connect()
    cuentas = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
               for t in ("articles", "landing_projects", "landing_events", "landing_certifications")}
    conn.close()
    assert cuentas == {"articles": 3, "landing_projects": 2, "landing_events": 2, "landing_certifications": 2}
