@echo off
REM Arranca la app y el tunel de Cloudflare para que otras personas entren.
REM Antes de usarlo: abre Ollama.
cd /d "%~dp0"

echo Iniciando el servidor (ventana "Servidor")...
start "Servidor" .venv\Scripts\python.exe server.py

echo.
echo Iniciando el tunel. Busca abajo un enlace que termina en .trycloudflare.com
echo y compartelo. Para apagar todo, cierra esta ventana y la ventana "Servidor".
echo.
"C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://127.0.0.1:8000
