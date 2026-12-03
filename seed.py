"""Carga en la base de datos el contenido que ya tienen tu blog y tu landing.

  data/posts_iniciales.json   -> artículos (como PUBLICADO, porque ya están visibles)
  data/landing_inicial.json   -> proyectos, eventos y certificaciones (visibles)

Es seguro ejecutarlo varias veces: lo que ya existe no se duplica.
Uso:  python seed.py
"""
import json
import sys
from pathlib import Path

from app.db import connect, init_db
from app.utils import now_iso, uuid7

DATOS = Path(__file__).parent / "data"

# tabla, columna de id, columna que identifica al elemento, columnas de datos, columnas JSON
LANDING = {
    "projects": ("landing_projects", "project_id", "title", ["title", "description", "technologies"], ["technologies"]),
    "events": ("landing_events", "event_id", "title", ["tag", "title", "description", "image", "alt_text"], []),
    "certifications": ("landing_certifications", "certification_id", "name", ["name", "institution", "year"], []),
}


def cargar_articulos(conn) -> tuple[int, int]:
    articulos = json.loads((DATOS / "posts_iniciales.json").read_text(encoding="utf-8"))
    nuevos = 0
    for a in articulos:
        if conn.execute("SELECT 1 FROM articles WHERE slug = ?", (a["slug"],)).fetchone():
            continue
        ahora = now_iso()
        conn.execute(
            "INSERT INTO articles (article_id, slug, title, category, display_date, summary, body, status, "
            "created_at, updated_at, published_at) VALUES (?,?,?,?,?,?,?, 'PUBLICADO', ?, ?, ?)",
            (uuid7(), a["slug"], a["title"], a["category"], a["display_date"], a["summary"], a["body"],
             ahora, ahora, a["display_date"] + "T00:00:00Z"),
        )
        nuevos += 1
    return nuevos, len(articulos)


def cargar_landing(conn) -> dict[str, tuple[int, int]]:
    datos = json.loads((DATOS / "landing_inicial.json").read_text(encoding="utf-8"))
    resumen = {}
    for tipo, (tabla, id_col, clave, cols, json_cols) in LANDING.items():
        nuevos = 0
        for posicion, item in enumerate(datos[tipo], start=1):
            if conn.execute(f"SELECT 1 FROM {tabla} WHERE {clave} = ?", (item[clave],)).fetchone():
                continue
            ahora = now_iso()
            valores = [json.dumps(item[c], ensure_ascii=False) if c in json_cols else item[c] for c in cols]
            todas = [id_col, *cols, "visible", "position", "created_at", "updated_at"]
            conn.execute(
                f"INSERT INTO {tabla} ({', '.join(todas)}) VALUES ({', '.join('?' * len(todas))})",
                [uuid7(), *valores, 1, posicion, ahora, ahora],
            )
            nuevos += 1
        resumen[tipo] = (nuevos, len(datos[tipo]))
    return resumen


def main() -> None:
    init_db()
    conn = connect()
    try:
        n, total = cargar_articulos(conn)
        print(f"Artículos:        {n} nuevos, {total - n} ya existían.")
        for tipo, (n, total) in cargar_landing(conn).items():
            print(f"{tipo.capitalize():<17} {n} nuevos, {total - n} ya existían.")
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
