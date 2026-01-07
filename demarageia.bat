@echo off
title Auto Start - Ollama & Tesseract
color 0A

echo ==========================================
echo   ⚙️  Demarrage automatique des services
echo ==========================================
echo.

:: Vérifier Tesseract
if exist "C:\Program Files\Tesseract-OCR\tesseract.exe" (
    echo  Tesseract detecte.
) else (
    echo Tesseract non detecte.
    echo Installation requise.
)

echo.
echo  Lancement d'Ollama...

:: Tuer un ancien process Ollama si nécessaire
taskkill /F /IM ollama.exe >nul 2>&1

:: Lancer Ollama en mode service
start "" "C:\Program Files\Ollama\ollama.exe" serve

echo.
echo Ollama relance.
echo Fermer cette fenetre si vous souhaitez.

timeout /t 5 >nul
exit
