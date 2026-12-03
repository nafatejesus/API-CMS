#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Se creó el archivo .env con rutas de ejemplo."
  echo "Ábrelo, escribe las rutas de tus sitios, guárdalo y vuelve a ejecutar este script."
  exit 0
fi

if [ ! -x .venv/bin/python ]; then
  echo "Primera vez: preparando el entorno, esto tarda un minuto..."
  python3 -m venv .venv \
    && .venv/bin/python -m pip install -r requirements.txt \
    && .venv/bin/python seed.py \
    || { echo "Algo falló. Revisa que Python 3 esté instalado: python3 --version"; exit 1; }
fi

echo
echo "CMS iniciado. Abre http://localhost:8000/docs en el navegador."
echo "Deja esta terminal abierta mientras lo uses. Ctrl+C para detenerlo."
echo
exec .venv/bin/python -m uvicorn app.main:app --reload
