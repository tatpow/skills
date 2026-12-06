#!/usr/bin/env python3
"""Probe local capabilities for Present Simple (Simplified vs Studio modes)."""
import importlib.util
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path


def has_py_mod(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def find_browser() -> str | None:
    candidates = [
        shutil.which("chromium"),
        shutil.which("google-chrome"),
        shutil.which("chrome"),
        shutil.which("msedge"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    return None


def find_powerpoint() -> str | None:
    candidates = [
        r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
        r"C:\Program Files (x86)\Microsoft Office\root\Office16\POWERPNT.EXE",
        "/Applications/Microsoft PowerPoint.app",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    return None


def has_pptxgenjs() -> bool:
    if not shutil.which("node"):
        return False
    try:
        r = subprocess.run(
            ["node", "-e", "require.resolve('pptxgenjs')"],
            capture_output=True,
            timeout=5,
        )
        return r.returncode == 0
    except Exception:
        return False


def main():
    has_node = shutil.which("node") is not None
    has_pillow = has_py_mod("PIL")
    has_pw = has_py_mod("playwright")
    browser = find_browser()
    soffice = shutil.which("soffice") or (
        r"C:\Program Files\LibreOffice\program\soffice.exe"
        if Path(r"C:\Program Files\LibreOffice\program\soffice.exe").exists()
        else None
    )
    ppt = find_powerpoint()

    report = {
        "os": platform.system(),
        "node": has_node,
        "pptxgenjs_resolvable": has_pptxgenjs(),
        "python_pillow": has_pillow,
        "python_playwright": has_pw,
        "python_pptx": has_py_mod("pptx"),
        "browser_executable": browser,
        "libreoffice_soffice": soffice,
        "microsoft_powerpoint": ppt,
        "recommended_modes": {
            "simplified_native_pillow": bool(has_node and has_pillow),
            "studio_web_layered": bool(has_node and has_pillow and has_pw and browser),
            "can_render_final_pptx": bool(soffice or (platform.system() == "Windows" and ppt)),
        },
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
