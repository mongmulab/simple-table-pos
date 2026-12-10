# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 빌드 스펙 (PRD 25장).
# 빌드 전 frontend 를 'npm run build' 하여 frontend/dist 가 존재해야 한다.
# 사용: backend 디렉토리에서  pyinstaller SimpleTablePOS.spec
import os

block_cipher = None

# backend/ 기준. 프로젝트 루트 = 상위 디렉토리
ROOT = os.path.abspath(os.path.join(os.getcwd(), ".."))
FRONT_DIST = os.path.join(ROOT, "frontend", "dist")

datas = []
if os.path.isdir(FRONT_DIST):
    # frontend/dist 전체를 번들 내 frontend_dist 로 포함
    for dirpath, _dirs, files in os.walk(FRONT_DIST):
        for f in files:
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(dirpath, FRONT_DIST)
            target = "frontend_dist" if rel == "." else os.path.join("frontend_dist", rel)
            datas.append((full, target))

a = Analysis(
    ["run.py"],
    pathex=[os.getcwd()],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "uvicorn.logging",
        "uvicorn.loops.auto",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets.auto",
        "uvicorn.lifespan.on",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="SimpleTablePOS",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    icon=None,
)
