from pathlib import Path

from pypdf import PdfReader
from docx import Document
import pymupdf



def load_document(file_path: str):

    path = Path(file_path)

    extension = path.suffix.lower()

    # if extension == ".pdf":

    #     reader = PdfReader(file_path)

    #     pages = []

    #     for page_number, page in enumerate(reader.pages, start=1):

    #         text = page.extract_text() or ""

    #         if text.strip():

    #             pages.append({
    #                 "page_number": page_number,
    #                 "content": text
    #             })

    #     return pages
    if extension == ".pdf":

        pdf = pymupdf.open(file_path)

        pages = []

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text("text") or ""

            if text.strip():

                pages.append({
                    "page_number": page_number,
                    "content": text
                })

        pdf.close()

        return pages


    elif extension == ".docx":

        document = Document(file_path)

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

        return [{
            "page_number": None,
            "content": text
        }]

    elif extension == ".txt":

        with open(file_path, "r", encoding="utf-8") as file:

            text = file.read()

        return [{
            "page_number": None,
            "content": text
        }]

    else:

        raise ValueError("Unsupported file format")