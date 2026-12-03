@echo off
setlocal
cd /d "%~dp0"

if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo Se creo el archivo .env con rutas de ejemplo.
  echo Se abrira en el Bloc de notas: escribe las rutas de tus sitios, guardalo y vuelve a ejecutar este archivo.
  notepad ".env"
  pause
  goto :eof
)

if not exist ".venv\Scripts\python.exe" (
  echo Primera vez: preparando el entorno, esto tarda un minuto...
  python -m venv .venv || goto :error
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :error
  ".venv\Scripts\python.exe" seed.py || goto :error
)

echo.
echo CMS iniciado. Abre http://localhost:8000/docs en el navegador.
echo Deja esta ventana abierta mientras lo uses. Ctrl+C para detenerlo.
echo.
".venv\Scripts\python.exe" -m uvicorn app.main:app --reload
goto :eof

:error
echo.
echo Algo fallo. Revisa que Python este instalado: escribe  python --version
pause
