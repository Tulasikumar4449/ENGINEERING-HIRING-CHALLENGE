from pathlib import Path
import PyPDF2

path = Path('Purplle Tech Challenge 2026 _ Round 2 Problem Statement480e74e.pdf')
reader = PyPDF2.PdfReader(str(path))
for i, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ''
    print(f'--- PAGE {i} ---')
    print(text)
