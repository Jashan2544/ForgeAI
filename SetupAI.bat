@echo off
setlocal
set "PATH=%LOCALAPPDATA%\Programs\Ollama;%PATH%"
where ollama >nul 2>&1
if errorlevel 1 (
  winget install --id Ollama.Ollama -e --source winget
  if errorlevel 1 goto failed
)
ollama list >nul 2>&1
if errorlevel 1 (
  start "" /b ollama serve >nul 2>&1
  timeout /t 6 >nul
)
ollama pull all-minilm || goto failed
ollama pull qwen2.5:3b || goto failed
ollama pull llama3.2:1b || goto failed
echo Setup complete. Run Start.bat to open ForgeAI.
if "%1"=="" pause
exit /b 0
:failed
echo Check your internet connection and Ollama installation, then retry.
if "%1"=="" pause
exit /b 1
