import pytesseract
import pyautogui
import time
import requests

# --- Chemin Tesseract ---
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# === 1) Récupérer un point avec la souris ===
def pick_point(message):
    print()
    print(message)
    input("Quand la souris est bien placée, appuie sur Entrée ici dans le terminal...")
    x, y = pyautogui.position()
    print(f"  -> point = ({x}, {y})")
    return x, y


# === 2) Sélection de la zone de la question ===
def select_area():
    print("👉 On va définir la zone de la QUESTION seulement.")

    x1, y1 = pick_point("Place la souris sur le COIN HAUT GAUCHE de la question.")
    x2, y2 = pick_point("Place la souris sur le COIN BAS DROIT de la question.")

    left = min(x1, x2)
    top = min(y1, y2)
    width = abs(x2 - x1)
    height = abs(y2 - y1)

    print(f"Zone capturée : left={left}, top={top}, w={width}, h={height}")
    return left, top, width, height


# === 3) OCR sur cette zone ===
def read_zone_text(region):
    img = pyautogui.screenshot(region=region)
    text = pytesseract.image_to_string(img).strip()
    return text


# === 4) Appel à Ollama ===
def ai_answer(question):
    prompt = (
        "On te donne une petite question courte (maths ou texte). "
        "Répond UNIQUEMENT par la réponse finale, sans phrase autour.\n\n"
        f"Question : {question}"
    )

    r = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "gemma3:4b",
            "prompt": prompt,
            "stream": False   # IMPORTANT : une seule réponse JSON
        },
        timeout=60
    )

    # Si jamais ça bug, on affiche la réponse brute
    try:
        data = r.json()
    except Exception:
        print("⚠ Réponse brute d'Ollama (pas du JSON propre) :")
        print(r.text)
        raise

    return data["response"].strip()


# === 5) Écrire la réponse dans le champ ===
def write_answer(answer):
    print("⏳ Pause 2 secondes avant d'écrire...")
    time.sleep(2)   # ⇦ ici tu peux mettre 3, 4, 5 secondes si tu veux plus
    pyautogui.write(answer, interval=0.05)
    pyautogui.press("enter")


# === 6) Programme principal ===
print("=== BOT CTF ===")
region = select_area()

print("\n📸 Capture & OCR de la zone...")
question = read_zone_text(region)
print("Question détectée :", repr(question))

print("\n🤖 Envoi à l'IA…")
answer = ai_answer(question)
print("Réponse IA :", repr(answer))

print("\n⌨️ Écriture automatique dans 2 secondes...")
write_answer(answer)

print("✔ Terminé !")
