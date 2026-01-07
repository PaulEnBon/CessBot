Write-Host "=== Installation du bot ===`n"

# 1) Vérifier que winget est dispo
if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "❌ winget n'est pas disponible sur ce Windows."
    Write-Host "Active le Microsoft Store et les mises à jour, puis réessaie."
    exit 1
}

# 2) Installer Tesseract OCR
Write-Host "`n📦 Installation de Tesseract OCR..."
winget install -e --id UB-Mannheim.TesseractOCR --silent --accept-package-agreements --accept-source-agreements

# 3) Installer Ollama
Write-Host "`n📦 Installation de Ollama..."
winget install -e --id Ollama.Ollama --silent --accept-package-agreements --accept-source-agreements

Write-Host "`n⏳ Merci de fermer et rouvrir ta session Windows si c'est la première installation d'Ollama."

# 4) Télécharger le modèle pour le bot
Write-Host "`n⬇️ Téléchargement du modèle gemma3:4b pour Ollama..."
ollama pull gemma3:4b

Write-Host "`n✅ Installation terminée."
Write-Host "Tu peux maintenant lancer : bot_gui.exe"
