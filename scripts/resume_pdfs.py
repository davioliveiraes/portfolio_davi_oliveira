"""Gera os PDFs do currículo (português e inglês) a partir de docs/curriculo/.

Usa o Chrome instalado, em modo headless:

    make curriculo        (ou: python scripts/resume_pdfs.py)

Se o Chrome não for encontrado, informe o caminho na variável CHROME.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    "curriculo.html": "davi-oliveira.pdf",
    "resume-en.html": "en/davi-oliveira.pdf",
}
CHROME_CANDIDATES = (
    os.environ.get("CHROME"),
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "google-chrome",
    "chromium",
)


def find_chrome():
    for candidate in CHROME_CANDIDATES:
        found = candidate and shutil.which(candidate)
        if found:
            return found
    sys.exit("Chrome não encontrado. Informe o caminho na variável CHROME.")


def main():
    chrome = find_chrome()
    for source, target in SOURCES.items():
        output = ROOT / "static" / "docs" / target
        output.parent.mkdir(parents=True, exist_ok=True)
        # Perfil próprio: não depende do Chrome aberto pela pessoa
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            subprocess.run(
                [
                    chrome,
                    "--headless=new",
                    "--disable-gpu",
                    f"--user-data-dir={profile}",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={output}",
                    (ROOT / "docs" / "curriculo" / source).as_uri(),
                ],
                check=True,
                capture_output=True,
                timeout=60,
            )
        print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
