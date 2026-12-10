"""Simple Table POS 실행 진입점.

개발: python backend/run.py  또는  uvicorn app.main:app --reload (backend 디렉토리에서)
배포: PyInstaller 로 이 파일을 빌드.
"""
from __future__ import annotations

import socket
import threading
import time
import webbrowser

import uvicorn

from app.config import load_settings, setup_logging

logger = setup_logging()


def _open_browser(port: int):
    time.sleep(1.5)
    try:
        webbrowser.open(f"http://localhost:{port}")
    except Exception:  # noqa: BLE001
        pass


def _local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:  # noqa: BLE001
        return "127.0.0.1"


def main():
    settings = load_settings()
    port = int(settings.get("server_port", 8000))

    ip = _local_ip()
    logger.info("=" * 50)
    logger.info(" Simple Table POS 시작")
    logger.info(" PC 접속:     http://localhost:%d", port)
    if settings.get("lan_access", True):
        logger.info(" 태블릿 접속: http://%s:%d", ip, port)
    else:
        logger.info(" 태블릿 접속: 꺼짐 (환경 설정에서 켤 수 있습니다)")
    logger.info("=" * 50)

    threading.Thread(target=_open_browser, args=(port,), daemon=True).start()

    # 앱 객체를 직접 전달한다. import 문자열("app.main:app") 방식은
    # PyInstaller 로 패키징된 EXE 에서 모듈을 찾지 못해 실패하므로 사용하지 않는다.
    from app.main import app as asgi_app

    host = "0.0.0.0" if settings.get("lan_access", True) else "127.0.0.1"
    uvicorn.run(asgi_app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    import multiprocessing

    multiprocessing.freeze_support()  # PyInstaller 패키징 시 자식 프로세스 보호
    main()
