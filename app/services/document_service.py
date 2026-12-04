import os
import json
import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.db.models import Document, DocumentChunk

from app.rag.document_loader import load_document

from app.rag.text_splitter import split_document


UPLOAD_DIR = "uploads"

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

MAX_FILE_SIZE = 20 * 1024 * 1024


os.makedirs(UPLOAD_DIR, exist_ok=True)


async def ingest_document(
    file: UploadFile,
    db: Session
):

    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise ValueError("Unsupported file format")

    filename = f"{uuid.uuid4().hex}{extension}"

    file_path = os.path.join(UPLOAD_DIR, filename)

    file_size = 0

    try:

        with open(file_path, "wb") as buffer:

            while content := await file.read(1024 * 1024):

                file_size += len(content)

                if file_size > MAX_FILE_SIZE:

                    raise ValueError("File exceeds 20 MB limit")

                buffer.write(content)

        if file_size == 0:

            raise ValueError("Empty file uploaded")

        # Step 1: Save document information

        document = Document(
            filename=file.filename,
            file_type=extension,
            file_path=file_path,
            status="processing"
        )

        db.add(document)

        db.flush()

        # Step 2: Extract document text

        pages = load_document(file_path)

        if not pages or not any(
            page["content"].strip() for page in pages
        ):

            raise ValueError("No extractable text found")

        # Step 3: Split extracted text

        chunks = split_document(pages)

        # Step 4: Save chunks

        for index, chunk in enumerate(chunks):

            db_chunk = DocumentChunk(

                document_id=document.id,

                content=chunk["content"],

                chunk_index=index,

                page_number=chunk["page_number"],

                metadata_json=json.dumps({
                    "source": file.filename,
                    "page_number": chunk["page_number"],
                    "chunk_index": index
                })
            )

            db.add(db_chunk)

        document.status = "processed"

        db.commit()

        db.refresh(document)

        return {

            "message": "Document uploaded successfully",

            "document_id": document.id,

            "filename": document.filename,

            "total_chunks": len(chunks),

            "status": document.status

        }

    except Exception:

        db.rollback()

        if os.path.exists(file_path):

            os.remove(file_path)

        raise Exception("Something went wrong")

    finally:

        await file.close()