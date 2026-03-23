import pdfplumber
from docx import Document

def parse_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text

def parse_docx(file):
    doc = Document(file)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text

def extract_text(file):
    name = file.name.lower()
    if name.endswith('.pdf'):
        return parse_pdf(file)
    elif name.endswith('.docx'):
        return parse_docx(file)
    else:
        return file.getvalue().decode('utf-8', errors='ignore')
