import csv
import os
import time
import serial

PORTA = "/dev/ttyACM0"
BAUD_RATE = 115200
ARQUIVO_CSV = os.path.abspath("desbalanceada-2-t30.csv")

with serial.Serial(PORTA, BAUD_RATE, timeout=1) as ser, open(ARQUIVO_CSV, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["tempo_ms", "x", "y", "z"])
    f.flush()

    linhas_salvas = 0
    inicio = None
    print(f"Salvando em: {ARQUIVO_CSV}")
    print(f"Conectado em {PORTA}. Aguardando dados... (Ctrl+C para parar)")

    try:
        while True:
            linha = ser.readline().decode("utf-8", errors="ignore").strip()
            if not linha:
                continue

            partes = [p.strip() for p in linha.split(",")]

            try:
                valores = [float(p) for p in partes]
            except ValueError:
                print(f"\n[Arduino] {linha}")
                continue

            if len(valores) == 4:
                writer.writerow(partes)
            elif len(valores) == 3:
                if inicio is None:
                    inicio = time.monotonic()
                tempo_ms = int((time.monotonic() - inicio) * 1000)
                writer.writerow([tempo_ms] + partes)
            else:
                print(f"\n[Ignorado - {len(valores)} colunas] {linha}")
                continue

            f.flush()
            linhas_salvas += 1
            print(f"\rLinhas salvas: {linhas_salvas}", end="")

    except KeyboardInterrupt:
        print(f"\nColeta encerrada. {linhas_salvas} linhas salvas em: {ARQUIVO_CSV}")
