from locust import HttpUser, task, between
import random

QUESTIONS = [
    "¿Qué es una función continua?",
    "Define límite de una función.",
    "¿En qué consiste el teorema del valor intermedio?",
    "Da un ejemplo de continuidad uniforme.",
    "¿Qué es una derivada?"
]
CONCEPTS = [
    "Límites", "Funciones continuas", "Derivadas",
    "Continuidad uniforme", "Teorema del valor intermedio"
]

class RAGUser(HttpUser):
    wait_time = between(0.5, 2.0)
    file_name = None

    def on_start(self):
        try:
            r = self.client.get("/ai/files", name="/ai/files", timeout=30)
            if r.ok:
                items = r.json().get("items", [])
                if items:
                    self.file_name = random.choice(items)["file_name"]
        except Exception:
            pass

    @task(9)
    def ask(self):
        q = random.choice(QUESTIONS)
        payload = {"question": q, "file_name": self.file_name}
        self.client.post("/ai/ask", json=payload, name="/ai/ask", timeout=120)

    @task(1)
    def guide(self):
        # carga pesada, peso 1
        k = random.choice([2, 3])
        cs = random.sample(CONCEPTS, k=k)
        payload = {"concepts": cs, "file_name": self.file_name}
        self.client.post("/ai/guide", json=payload, name="/ai/guide", timeout=600)
