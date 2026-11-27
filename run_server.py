import os
import threading
import uvicorn
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
KEY_FILE = BASE_DIR / "key.pem"
CERT_FILE = BASE_DIR / "cert.pem"

def run_http(port: int = 8000):
    print(f"Serving HTTP on http://0.0.0.0:{port}...")
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=port,
        reload=False,
        log_level="info"
    )

def run_https(port: int = 8443):
    if KEY_FILE.exists() and CERT_FILE.exists():
        print(f"Serving HTTPS on https://0.0.0.0:{port} (for Mobile Mic permission)...")
        uvicorn.run(
            "backend.main:app",
            host="0.0.0.0",
            port=port,
            ssl_keyfile=str(KEY_FILE),
            ssl_certfile=str(CERT_FILE),
            reload=False,
            log_level="info"
        )

if __name__ == "__main__":
    # Render, Railway or Cloud host provides dynamic $PORT
    env_port = os.environ.get("PORT")
    if env_port:
        port = int(env_port)
        print(f"Cloud environment detected (Render/Railway). Starting on port {port}...")
        run_http(port)
    else:
        # Local development: run HTTP (8000) and HTTPS (8443)
        t_http = threading.Thread(target=run_http, args=(8000,), daemon=True)
        t_http.start()

        if KEY_FILE.exists() and CERT_FILE.exists():
            run_https(8443)
        else:
            t_http.join()
