"""Manual mode does not call a model or send photographs anywhere automatically.

Reserved entry point for the future API-backed queue consumer. The studio handles
queued -> processing -> completed today. Fail closed for other provider settings.
"""
import os
import time


def main():
    if os.getenv("GENERATION_PROVIDER", "manual") != "manual":
        raise RuntimeError(
            "Automatic generation is not enabled. Use the manual studio.")
    print('{"event":"worker_ready","provider":"manual","automatic_calls":false}', flush=True)
    while True:
        time.sleep(30)


if __name__ == "__main__":
    main()
