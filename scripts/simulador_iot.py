"""Simula un sensor de arnés (no hay hardware real disponible para este proyecto)."""
import argparse
import os
import random
import time

import httpx

URL_BASE = os.environ.get("TITAN_API_URL", "http://localhost:8000")
API_KEY = os.environ.get("IOT_API_KEY", "changeme_iot_key")
DISPOSITIVO = "arnes-sensor-01"

EVENTOS = ["lectura_normal"] * 8 + ["caida_detectada", "desconexion_arnes"]


def enviar_evento(id_trabajador: int) -> None:
    tipo_evento = random.choice(EVENTOS)
    valor = (
        round(random.uniform(0.1, 1.2), 2)
        if tipo_evento == "lectura_normal"
        else round(random.uniform(3.5, 9.8), 2)
    )

    respuesta = httpx.post(
        f"{URL_BASE}/api/iot/eventos",
        json={
            "id_trabajador": id_trabajador,
            "dispositivo": DISPOSITIVO,
            "tipo_evento": tipo_evento,
            "valor": valor,
        },
        headers={"X-IoT-Key": API_KEY},
        timeout=10,
    )
    print(f"[{tipo_evento}] valor={valor} -> {respuesta.status_code} {respuesta.json().get('message')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulador de sensor IoT para TITAN")
    parser.add_argument("--trabajador", type=int, required=True, help="id_usuario del trabajador a simular")
    parser.add_argument("--intervalo", type=int, default=10, help="segundos entre lecturas")
    parser.add_argument("--once", action="store_true", help="enviar una sola lectura y salir")
    args = parser.parse_args()

    if args.once:
        enviar_evento(args.trabajador)
        return

    print(f"Simulando sensor de arnés para el trabajador {args.trabajador} cada {args.intervalo}s (Ctrl+C para detener)")
    while True:
        enviar_evento(args.trabajador)
        time.sleep(args.intervalo)


if __name__ == "__main__":
    main()
