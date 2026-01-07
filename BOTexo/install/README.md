📘 README – BOTexo

Un bot capable de :

Lire une zone de ton écran (OCR)

Extraire la question dans cette zone

Envoyer la question à Ollama + modèle gemma3:4b

Récupérer la réponse

L’écrire automatiquement dans le champ d’entrée

Interface GUI simple pour choisir la zone + lancer le bot

⚠️ Usage prévu uniquement pour des CTF / environnements contrôlés.
Ne pas utiliser sur des plateformes réelles protégées.

🛠️ 1. Installation automatique (Windows)

Le projet contient un fichier :

install.ps1


Il installe automatiquement :

Tesseract OCR

Ollama

Le modèle gemma3:4b

▶️ Pour lancer l’installation :

Clique droit → Exécuter avec PowerShell

Si Windows bloque :

Set-ExecutionPolicy Bypass -Scope Process -Force


Relance install.ps1

🧰 2. Installation manuelle (si besoin)
1. Installer Python

https://www.python.org/downloads/

Coche "Add to PATH".

2. Installer les dépendances :
pip install pytesseract pyautogui pillow requests numpy opencv-python

3. Installer Tesseract OCR

https://github.com/UB-Mannheim/tesseract/wiki

Chemin Windows par défaut :

C:\Program Files\Tesseract-OCR\tesseract.exe

4. Installer Ollama

https://ollama.com/download

Puis télécharger le modèle :

ollama pull gemma3:4b

🖥️ 3. Interface Graphique (GUI)

Une fenêtre permet de :

sélectionner la zone à capturer

configurer le délai

lancer le bot

voir la question détectée et la réponse générée

relancer autant de fois que tu veux

🚀 4. Utilisation
1️⃣ Lancer l’application

Si tu as construit l’exécutable :

bot.exe


Sinon en Python :

python bot.py

2️⃣ Dans la GUI :

Clique sur Sélectionner une zone

Utilise ta souris (cliquer, tirer, relâcher)

Clique sur Lancer le bot

Le bot :

capture la zone

extrait le texte

envoie à l'IA locale

écrit la réponse automatiquement

💡 5. Fonctionnement technique
OCR

pyautogui.screenshot() → PIL → OpenCV → Tesseract

IA

Requête POST vers :

http://localhost:11434/api/generate


Modèle utilisé :

gemma3:4b

Automatisation

pyautogui.write() + pyautogui.press("enter")

📦 6. Build en .exe (PyInstaller)

Installer PyInstaller :

pip install pyinstaller


Puis créer l’exécutable :

pyinstaller --onefile --noconsole bot.py


Résultat dans :

dist/bot.exe

🧪 7. Conseils d’optimisation

Utiliser une zone très propre (fond blanc, texte sombre)

Régler la DPI Windows si l’OCR détecte mal

Agrandir la police des questions

Ajouter un délai configurable avant l'écriture

🔧 8. Fichiers du projet
BOTexo/
│
├── bot.py                  # Code principal avec GUI
├── install.ps1             # Installation automatique (Ollama + Tesseract)
├── README.md               # Ce fichier
├── requirements.txt        # Dépendances Python (optionnel)
└── dist/bot.exe            # Binaire généré après compilation

🧱 9. Prochaines améliorations possibles

Système de logs

Mode “boucle automatique”

Historique des réponses

Possibilité de définir plusieurs zones

Thème clair/sombre pour le GUI

Assistant interactif intégré

🎉 10. Auteur

Projet développé par Paul Bourdareau-Launay (MSI, 2025).