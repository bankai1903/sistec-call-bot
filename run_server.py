import threading
import uvicorn
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
KEY_FILE = BASE_DIR / "key.pem"
CERT_FILE = BASE_DIR / "cert.pem"

def run_http():
    print("Serving HTTP on http://0.0.0.0:8000...")
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="warning"
    )

def run_https():
    if KEY_FILE.exists() and CERT_FILE.exists():
        print("Serving HTTPS on https://0.0.0.0:8443 (for Mobile Mic permission)...")
        uvicorn.run(
            "backend.main:app",
            host="0.0.0.0",
            port=8443,
            ssl_keyfile=str(KEY_FILE),
            ssl_certfile=str(CERT_FILE),
            reload=False,
            log_level="warning"
        )

if __name__ == "__main__":
    t_http = threading.Thread(target=run_http, daemon=True)
    t_http.start()

    # Run HTTPS in main thread (or vice-versa)
    if KEY_FILE.exists() and CERT_FILE.exists():
        run_https()
    else:
        t_http.join()

