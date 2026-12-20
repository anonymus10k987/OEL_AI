#!/usr/bin/env bash
# Word report -> PDF. Needs python (Pillow, pygments), node (docx) and LibreOffice.
# Run python run_all.py first so results/ and report/generated/ are current.
set -e
cd "$(dirname "$0")/../.."
python report/word/code_screenshot.py   # fallback images; report/screenshots/ (the group's own) wins
python report/word/tex2blocks.py
node report/word/build_docx.js
zip -d report/OEL_report_692e1f34.docx '*/' >/dev/null 2>&1 || true
soffice --headless --convert-to pdf --outdir report report/OEL_report_692e1f34.docx >/dev/null
echo "report/OEL_report_692e1f34.pdf"
