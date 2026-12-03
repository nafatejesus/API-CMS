import os

from app import config


def test_env_lee_comillas_comentarios_y_respeta_la_terminal(tmp_path, monkeypatch):
    monkeypatch.setattr(os, "environ", {"D_X": "desde la terminal"})  # copia aislada: no contamina otras pruebas
    env = tmp_path / ".env"
    env.write_text(
        "\ufeff# comentario\n"
        "A_X='C:\\Users\\Jesus\\Documents\\Aplicaciones web\\Blog\\posts.js'\n"
        'B_X="valor con comillas dobles"\n'
        "export C_X = sin comillas  \n"
        "D_X=del archivo\n"
        "\n"
        "linea sin igual\n",
        encoding="utf-8",
    )
    config._load_env_file(env)
    assert os.environ["A_X"] == r"C:\Users\Jesus\Documents\Aplicaciones web\Blog\posts.js"
    assert os.environ["B_X"] == "valor con comillas dobles"
    assert os.environ["C_X"] == "sin comillas"
    assert os.environ["D_X"] == "desde la terminal"  # la terminal gana al .env
    assert "linea sin igual" not in os.environ


def test_sin_archivo_env_no_falla(tmp_path):
    config._load_env_file(tmp_path / "no-existe.env")


def test_env_con_finales_de_linea_de_windows(tmp_path, monkeypatch):
    monkeypatch.setattr(os, "environ", {})
    env = tmp_path / ".env"
    env.write_bytes(b"POSTS_JS_PATH='C:\\x\\posts.js'\r\nLANDING_JS_PATH='C:\\x\\landing-data.js'\r\n")
    config._load_env_file(env)
    assert os.environ["POSTS_JS_PATH"] == r"C:\x\posts.js"
    assert os.environ["LANDING_JS_PATH"] == r"C:\x\landing-data.js"
