@echo off
title MICROCOUNT AI — Local Server Launcher
echo =======================================================
echo          MICROCOUNT AI v2.0.1 - LOCAL HOSTING         
echo =======================================================
echo.

set "PATH=C:\Program Files\nodejs;C:\Users\HP\AppData\Local\Programs\Python\Python312;C:\Users\HP\AppData\Local\Programs\Python\Python312\Scripts;%PATH%"
set "PYTHONPATH=d:\Microcount AI;d:\Microcount AI\backend;d:\Microcount AI\venv_gpu\Lib\site-packages;%PYTHONPATH%"

echo [1/3] Starting FastAPI Backend on http://127.0.0.1:8000 ...
start "MicroCount AI - Backend" cmd /k "cd /d "%~dp0" && set "PYTHONPATH=d:\Microcount AI;d:\Microcount AI\backend;d:\Microcount AI\venv_gpu\Lib\site-packages" && "C:\Users\HP\AppData\Local\Programs\Python\Python312\python.exe" backend/main.py"

echo [2/3] Starting Vite Frontend on http://localhost:5173 ...
start "MicroCount AI - Frontend" cmd /k "cd /d "%~dp0" && "C:\Program Files\nodejs\npm.cmd" run dev -- --host 127.0.0.1 --port 5173"

echo [3/3] Waiting for servers to initialize...
timeout /t 5 /nobreak >nul

echo.
echo Opening MICROCOUNT AI in your default web browser...
start http://localhost:5173

echo.
echo =======================================================
echo MICROCOUNT AI is now running locally:
echo   Frontend : http://localhost:5173
echo   Backend  : http://127.0.0.1:8000
echo   API Docs : http://127.0.0.1:8000/docs
echo =======================================================
echo Keep the backend and frontend terminal windows open.
echo Press any key to exit this launcher window...
pause >nul
