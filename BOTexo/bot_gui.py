import pytesseract
import pyautogui
import time
import requests
import cv2
import numpy as np
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import os

# ---------- MÉTA (nom d'appli / éditeur) ----------
APP_NAME = "CTF Screen Bot"
APP_VERSION = "1.1.0"
APP_AUTHOR = "PaulEnMieux"
APP_DESCRIPTION = (
    "Bot de CTF qui lit une question sur l'écran,\n"
    "envoie la question à un modèle Ollama local,\n"
    "et tape automatiquement la réponse ou clique sur un bouton."
)

# --- Chemin Tesseract (à adapter si besoin) ---
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# --- Templates de boutons (fichiers .png à mettre dans le même dossier) ---
BUTTON_TEMPLATES = {
    "a": "btn_A.png",
    "b": "btn_B.png",
    "c": "btn_C.png",
    "d": "btn_D.png",
    "oui": "btn_oui.png",
    "non": "btn_non.png",
}


# ---------- LOGIQUE EXISTANTE (OCR + OLLAMA + TYPING) ----------

def select_area():
    """Ouvre une fenêtre pour que l'utilisateur trace un rectangle sur l'écran."""
    screenshot = pyautogui.screenshot()
    img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    selection = {"start": None, "end": None, "done": False}

    def mouse_callback(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            selection["start"] = (x, y)
            selection["end"] = None
        elif event == cv2.EVENT_LBUTTONUP:
            selection["end"] = (x, y)
            selection["done"] = True

    cv2.namedWindow("Sélectionne la zone de la question")
    cv2.setMouseCallback("Sélectionne la zone de la question", mouse_callback)

    while True:
        display = img.copy()
        if selection["start"] and not selection["end"]:
            cv2.circle(display, selection["start"], 5, (0, 255, 0), -1)
        if selection["start"] and selection["end"]:
            cv2.rectangle(display, selection["start"], selection["end"], (0, 255, 0), 2)

        cv2.imshow("Sélectionne la zone de la question", display)
        if cv2.waitKey(1) & 0xFF == 27:
            break
        if selection["done"]:
            break

    cv2.destroyAllWindows()
    return selection["start"], selection["end"]


def read_zone_text(start, end):
    """Fait un screenshot uniquement dans le rectangle sélectionné et lance l’OCR."""
    if not start or not end:
        return ""
    x1, y1 = start
    x2, y2 = end
    # Normalisation (si tu tires de droite à gauche par ex.)
    left = min(x1, x2)
    top = min(y1, y2)
    width = abs(x2 - x1)
    height = abs(y2 - y1)

    img = pyautogui.screenshot(region=(left, top, width, height))
    text = pytesseract.image_to_string(img, lang="eng")  # ou "fra" si nécessaire
    return text.strip()


def ai_answer(question, model_name="gemma3:4b"):
    """Appelle Ollama en local et renvoie uniquement la réponse (sans blabla)."""
    prompt = (
        "Tu es un assistant pour résoudre des petites questions de CTF.\n"
        "Question : " + question + "\n"
        "Donne UNIQUEMENT la réponse finale, sans expliquer, sans phrases en plus, "
        "sans répéter la question. "
        "Si la question est à choix multiples (A, B, C, D), réponds UNIQUEMENT par la lettre correspondante. "
        "Si la question demande une liste, réponds par une liste séparée par des virgules. "
        "Si la question demande un nombre, réponds uniquement par ce nombre. "
        "Si tu relèves une faute dans la question, corrige-la dans ta réponse en donnant le faux mot suivi du bon mot entre parenthèses."
    )

    r = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": model_name, "prompt": prompt, "stream": False},
        timeout=120,
    )
    data = r.json()
    # Selon la version d’Ollama, la structure peut légèrement varier
    if isinstance(data, dict) and "response" in data:
        return data["response"].strip()
    else:
        return str(data)


def write_answer(answer, delay_before_type=1.0):
    """Tape automatiquement la réponse après un petit délai."""
    time.sleep(delay_before_type)
    pyautogui.write(answer, interval=0.03)
    pyautogui.press("enter")


def normalize_answer_for_button(answer: str) -> str:
    """Nettoie la réponse de l'IA pour la faire correspondre aux clés de BUTTON_TEMPLATES."""
    if not answer:
        return ""
    ans = answer.strip().lower()

    # Cas classiques genre "réponse : A" ou "A." etc.
    if len(ans) > 1 and ans[0] in ["a", "b", "c", "d"] and ans[1] in [".", ")", ":", "-"]:
        ans = ans[0]

    # Nettoyage simple
    ans = ans.replace(".", "").replace(")", "").strip()

    return ans


def click_answer_button(answer: str, delay_before_click: float = 1.0):
    """
    Mode bouton :
    - Normalise la réponse (ex: 'A.' -> 'a')
    - Cherche l'image du bouton correspondant
    - Clique dessus si trouvé
    """
    ans = normalize_answer_for_button(answer)
    if not ans:
        raise RuntimeError("Réponse IA vide, impossible de cliquer sur un bouton.")

    template_file = BUTTON_TEMPLATES.get(ans)
    if not template_file:
        raise RuntimeError(f"Aucun template de bouton configuré pour la réponse : '{ans}'.")

    if not os.path.exists(template_file):
        raise RuntimeError(f"Fichier template introuvable : {template_file}")

    time.sleep(delay_before_click)  # te laisse le temps de mettre le focus sur la bonne fenêtre

    # Recherche du bouton à l'écran
    location = pyautogui.locateOnScreen(template_file, confidence=0.8)
    if not location:
        raise RuntimeError(f"Bouton '{ans}' introuvable à l'écran avec le template {template_file}.")

    center = pyautogui.center(location)
    pyautogui.click(center.x, center.y)


# ------------------------- GUI PRO -----------------------------

class BotApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # --- Fenêtre principale ---
        self.title(APP_NAME)
        self.geometry("780x500")
        self.resizable(False, False)
        self.configure(bg="#020617")  # fond presque noir

        # === BARRE DE MENU + À PROPOS ===
        menubar = tk.Menu(self)
        menu_aide = tk.Menu(menubar, tearoff=0)
        menu_aide.add_command(label="À propos…", command=self.show_about)
        menubar.add_cascade(label="Aide", menu=menu_aide)
        self.config(menu=menubar)

        # --- Style ttk ---
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Main.TFrame",
            background="#020617",
        )
        style.configure(
            "Card.TFrame",
            background="#020617",
            relief="flat",
        )
        style.configure(
            "TLabel",
            background="#020617",
            foreground="#e5e7eb",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Title.TLabel",
            font=("Segoe UI Semibold", 18),
            foreground="#f9fafb",
            background="#020617",
        )
        style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 11),
            foreground="#9ca3af",
            background="#020617",
        )
        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=6,
            foreground="#e5e7eb",
            background="#1f2937",
        )
        style.map(
            "TButton",
            background=[("active", "#374151")],
        )
        style.configure(
            "Accent.TButton",
            font=("Segoe UI Semibold", 10),
            padding=6,
            foreground="#f9fafb",
            background="#2563eb",
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#1d4ed8")],
        )

        # --- Variables ---
        self.start = None
        self.end = None
        self.model_var = tk.StringVar(value="gemma3:4b")
        self.delay_var = tk.DoubleVar(value=1.0)
        self.mode_var = tk.StringVar(value="Texte (taper la réponse)")  # nouveau

        # --- Layout ---
        main = ttk.Frame(self, style="Main.TFrame", padding=20)
        main.pack(fill="both", expand=True)

        # Header
        header = ttk.Frame(main, style="Main.TFrame")
        header.pack(fill="x", pady=(0, 10))

        ttk.Label(
            header,
            text=APP_NAME,
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="Sélectionne une zone de question à l’écran puis laisse le bot lire, réfléchir et répondre.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        # Top controls
        top_frame = ttk.Frame(main, style="Main.TFrame")
        top_frame.pack(fill="x", pady=(15, 10))

        # Zone modèle
        model_frame = ttk.Frame(top_frame, style="Main.TFrame")
        model_frame.pack(side="left", padx=(0, 30))

        ttk.Label(model_frame, text="Modèle Ollama").pack(anchor="w")
        model_entry = ttk.Entry(model_frame, textvariable=self.model_var, width=20)
        model_entry.pack(anchor="w", pady=3)

        # Zone délai
        delay_frame = ttk.Frame(top_frame, style="Main.TFrame")
        delay_frame.pack(side="left", padx=(0, 30))

        ttk.Label(delay_frame, text="Délai avant écriture / clic (s)").pack(anchor="w")
        delay_spin = ttk.Spinbox(
            delay_frame,
            from_=0.0,
            to=10.0,
            increment=0.5,
            textvariable=self.delay_var,
            width=10,
        )
        delay_spin.pack(anchor="w", pady=3)

        # Zone mode de réponse
        mode_frame = ttk.Frame(top_frame, style="Main.TFrame")
        mode_frame.pack(side="left", padx=(0, 30))

        ttk.Label(mode_frame, text="Mode de réponse").pack(anchor="w")
        mode_combo = ttk.Combobox(
            mode_frame,
            textvariable=self.mode_var,
            values=["Texte (taper la réponse)", "Bouton (cliquer sur un bouton)"],
            state="readonly",
            width=28,
        )
        mode_combo.pack(anchor="w", pady=3)

        # Boutons actions
        btn_frame = ttk.Frame(top_frame, style="Main.TFrame")
        btn_frame.pack(side="right")

        self.btn_select = ttk.Button(
            btn_frame,
            text="Sélectionner la zone de question",
            command=self.on_select_zone,
        )
        self.btn_select.pack(fill="x")

        self.btn_run = ttk.Button(
            btn_frame,
            text="Lancer une réponse",
            command=self.on_run_clicked,
        )
        self.btn_run.pack(fill="x", pady=(8, 0))

        # Log / console
        log_frame = ttk.Frame(main, style="Card.TFrame")
        log_frame.pack(fill="both", expand=True, pady=(10, 0))

        ttk.Label(log_frame, text="Journal :", style="Subtitle.TLabel").pack(anchor="w")

        self.log_text = tk.Text(
            log_frame,
            height=14,
            bg="#020617",
            fg="#e5e7eb",
            insertbackground="#e5e7eb",
            relief="flat",
            wrap="word",
            font=("Consolas", 9),
        )
        self.log_text.pack(fill="both", expand=True, pady=(5, 0))

        scrollbar = ttk.Scrollbar(
            log_frame,
            command=self.log_text.yview,
        )
        scrollbar.pack(side="right", fill="y")
        self.log_text["yscrollcommand"] = scrollbar.set

        # Footer
        footer = ttk.Frame(main, style="Main.TFrame")
        footer.pack(fill="x", pady=(6, 0))

        ttk.Label(
            footer,
            text="Assure-toi qu’Ollama tourne (ollama serve) et que le modèle est déjà téléchargé.",
            style="Subtitle.TLabel",
        ).pack(side="left", anchor="w")

        about_btn = ttk.Button(
            footer,
            text="À propos",
            command=self.show_about,
            style="Accent.TButton",
        )
        about_btn.pack(side="right", padx=(0, 4))

    # ---------- Fonctions GUI ----------

    def show_about(self):
        """Fenêtre À propos."""
        about_text = (
            f"{APP_NAME} v{APP_VERSION}\n"
            f"Par {APP_AUTHOR}\n\n"
            f"{APP_DESCRIPTION}\n\n"
            "Ce logiciel est prévu pour un usage CTF / démo\n"
            "sur des sites que tu contrôles."
        )
        messagebox.showinfo(f"À propos de {APP_NAME}", about_text)

    def log(self, text):
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")

    def on_select_zone(self):
        self.log(" Sélection de la zone de question…")
        self.withdraw()  # cache la fenêtre pour ne pas gêner la sélection
        time.sleep(0.3)
        self.start, self.end = select_area()
        self.deiconify()
        if self.start and self.end:
            self.log(f" Zone sélectionnée : {self.start} → {self.end}")
        else:
            self.log(" Aucune zone sélectionnée.")

    def on_run_clicked(self):
        if not (self.start and self.end):
            messagebox.showwarning(
                "Zone manquante",
                "Tu dois d'abord sélectionner la zone de la question.",
            )
            return

        model = self.model_var.get().strip()
        if not model:
            messagebox.showwarning(
                "Modèle manquant",
                "Merci d’indiquer un nom de modèle Ollama (ex : gemma3:4b).",
            )
            return

        # lancer dans un thread pour ne pas bloquer l'UI
        t = threading.Thread(target=self.run_bot_once, daemon=True)
        t.start()

    def run_bot_once(self):
        try:
            self.btn_run.state(["disabled"])
            self.log(" Capture + OCR en cours…")

            question = read_zone_text(self.start, self.end)
            if not question:
                self.log("Aucune question détectée (texte vide).")
                return

            self.log("Question détectée :")
            self.log("  " + question.replace("\n", " "))

            self.log(" Envoi à Ollama…")
            answer = ai_answer(question, model_name=self.model_var.get().strip())
            self.log("Réponse IA :")
            self.log("  " + answer)

            delay = float(self.delay_var.get())
            mode = self.mode_var.get()

            if mode.startswith("Texte"):
                self.log(f"⌨ Mode texte : écriture dans {delay}s… Clique dans le champ de réponse.")
                write_answer(answer, delay_before_type=delay)
                self.log(" Réponse écrite.")
            else:
                self.log(f"🔘 Mode bouton : clic dans {delay}s sur le bouton correspondant…")
                click_answer_button(answer, delay_before_click=delay)
                self.log(" Bouton cliqué.")

        except Exception as e:
            self.log(f"Erreur : {e}")
        finally:
            self.btn_run.state(["!disabled"])


if __name__ == "__main__":
    app = BotApp()
    app.mainloop()
