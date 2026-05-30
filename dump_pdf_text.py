from pathlib import Path
import PyPDF2

pdf_path = Path('Purplle Tech Challenge 2026 _ Round 2 Problem Statement480e74e.pdf')
text_path = Path('pdf_text.txt')
reader = PyPDF2.PdfReader(str(pdf_path))
with text_path.open('w', encoding='utf-8') as f:
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ''
        f.write(f'--- PAGE {i} ---\n')
        f.write(text)
        f.write('\n\n')
print('DONE', text_path)
