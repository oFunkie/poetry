import socket
import threading
import time
import unicodedata
from datetime import datetime

HOST = "0.0.0.0"
PORT = 1235
PENDING_FILE = "pending.txt"

MAX_BYTES = 2000       # taille max d'un poème
MAX_LINES = 30
MAX_LINE_LEN = 120
IDLE_TIMEOUT = 2.0     # fin de réception si plus rien n'arrive pendant 2s
TOTAL_TIMEOUT = 10     # durée max d'une connexion
COOLDOWN = 60          # 1 soumission par minute et par IP

last_submit = {}       # ip -> timestamp
file_lock = threading.Lock()


def read_submission(conn):
    """Lit jusqu'à EOF, timeout d'inactivité ou limite de taille."""
    conn.settimeout(IDLE_TIMEOUT)
    data = b""
    start = time.time()
    while len(data) <= MAX_BYTES and time.time() - start < TOTAL_TIMEOUT:
        try:
            chunk = conn.recv(1024)
        except socket.timeout:
            break
        if not chunk:
            break
        data += chunk
    return data


def clean(data):
    """Nettoie le texte : pas de séquences ANSI, pas de caractères de contrôle."""
    text = data.decode("utf-8", errors="replace")
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\t", "    ")

    # Supprime tous les caractères de contrôle sauf le saut de ligne
    # (ça élimine ESC, donc les séquences ANSI deviennent inoffensives)
    text = "".join(
        c for c in text
        if c == "\n" or not unicodedata.category(c).startswith("C")
    )

    lines = []
    for line in text.split("\n"):
        line = line.rstrip()[:MAX_LINE_LEN]
        if line.strip() == "---":   # évite de casser le séparateur du fichier
            continue
        lines.append(line)

    return "\n".join(lines).strip("\n")


def handle(conn, addr):
    ip = addr[0]
    try:
        now = time.time()
        if now - last_submit.get(ip, 0) < COOLDOWN:
            conn.sendall("Trop vite ! Réessaie dans une minute.\n".encode())
            return

        data = read_submission(conn)

        if len(data) > MAX_BYTES:
            conn.sendall(f"Poème trop long (max {MAX_BYTES} octets).\n".encode())
            return

        poem = clean(data)

        if len(poem) < 5 or poem.count("\n") + 1 > MAX_LINES:
            conn.sendall(f"Poème invalide (vide ou plus de {MAX_LINES} lignes).\n".encode())
            return

        last_submit[ip] = now
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M")

        with file_lock:
            with open(PENDING_FILE, "a", encoding="utf-8") as f:
                f.write(f"[{stamp}]\n{poem}\n---\n")

        print(f"Poème reçu ({len(poem)} caractères)")
        conn.sendall("Merci ! Ton poème est en attente de validation.\n".encode())
    except Exception as e:
        print(f"Erreur : {e}")
    finally:
        conn.close()


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"Serveur de soumission sur le port {PORT}...")

    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle, args=(conn, addr), daemon=True).start()
