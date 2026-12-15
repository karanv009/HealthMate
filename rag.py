
"""PDF ingestion and retrieval for HealthMate's medical RAG feature."""

from __future__ import annotations

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from typing import Iterable

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from document_parser import read_pdf_pages, validate_pdf


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
CHROMA_DIR = DATA_DIR / "chroma_db"
COLLECTION_NAME = "healthmate_medical_docs"


UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)


class GeminiRAGEmbeddings(Embeddings):
    """Use retrieval-specific task types for documents and questions."""

    def __init__(self) -> None:
        self.document_model = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            task_type="RETRIEVAL_DOCUMENT",
        )

        self.query_model = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            task_type="RETRIEVAL_QUERY",
        )

    def embed_documents(
        self, texts: list[str]
    ) -> list[list[float]]:
        return self.document_model.embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        return self.query_model.embed_query(text)


@lru_cache(maxsize=1)
def get_embeddings() -> GeminiRAGEmbeddings:
    return GeminiRAGEmbeddings()


@lru_cache(maxsize=1)
def get_vector_store() -> Chroma:
    """Return the persistent Chroma collection."""

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR),
    )


def _normalise_filename(filename: str) -> str:
    """Keep only the filename, not the supplied path."""

    return Path(filename).name[:180] or "uploaded.pdf"


def index_pdf(
    pdf_bytes: bytes,
    filename: str
) -> dict[str, object]:
    """Extract, split, embed and save a PDF."""

    # NEW: Use shared PDF validation.
    validate_pdf(pdf_bytes)

    document_id = sha256(pdf_bytes).hexdigest()
    safe_filename = _normalise_filename(filename)

    pdf_path = UPLOAD_DIR / f"{document_id}.pdf"

    store = get_vector_store()

    # Avoid indexing duplicate PDFs.
    existing = store.get(
        where={"document_id": document_id}
    )

    existing_ids = (
        existing.get("ids", [])
        if isinstance(existing, dict)
        else []
    )

    if existing_ids:
        return {
            "status": "already_indexed",
            "filename": safe_filename,
            "chunks": len(existing_ids),
        }

    # NEW: Extract PDF pages using the shared parser.
    extracted_pages = read_pdf_pages(pdf_bytes)

    # Convert extracted pages into LangChain Documents.
    pages = [
        Document(
            page_content=text,
            metadata={
                "source": safe_filename,
                "page": page_number - 1,
                "page_number": page_number,
                "document_id": document_id,
            },
        )
        for page_number, text in extracted_pages
    ]

    # Split extracted text into smaller chunks.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        add_start_index=True,
    )

    chunks = splitter.split_documents(pages)

    if not chunks:
        raise ValueError(
            "The PDF did not contain enough "
            "extractable text to index."
        )

    # Save the PDF after successful extraction.
    pdf_path.write_bytes(pdf_bytes)

    ids: list[str] = []

    for index, chunk in enumerate(chunks):

        chunk_signature = (
            f"{document_id}:{index}:"
            f"{chunk.metadata.get('page_number', 0)}:"
            f"{chunk.page_content}"
        )

        ids.append(
            sha256(
                chunk_signature.encode("utf-8")
            ).hexdigest()
        )

    # Generate embeddings and store them in ChromaDB.
    store.add_documents(
        documents=chunks,
        ids=ids
    )

    return {
        "status": "indexed",
        "filename": safe_filename,
        "chunks": len(chunks),
    }


def retrieve_documents(
    question: str,
    k: int = 4
) -> list[Document]:
    """Return the most relevant PDF chunks."""

    question = question.strip()

    if not question:
        return []

    store = get_vector_store()
    current = store.get()

    if not current or not current.get("ids"):
        return []

    return store.similarity_search(
        question,
        k=max(1, min(k, 8))
    )


def build_medical_context(
    documents: Iterable[Document]
) -> str:
    """Format retrieved chunks with source metadata."""

    sections: list[str] = []

    for number, document in enumerate(
        documents, start=1
    ):

        source = document.metadata.get(
            "source", "Unknown PDF"
        )

        page = document.metadata.get(
            "page_number", "Unknown"
        )

        sections.append(
            f"[Retrieved passage {number} | "
            f"Source: {source} | Page: {page}]\n"
            f"{document.page_content}"
        )

    return "\n\n---\n\n".join(sections)


def get_source_references(
    documents: Iterable[Document]
) -> list[dict[str, str]]:
    """Return unique filename and page references."""

    references: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for document in documents:

        source = str(
            document.metadata.get(
                "source", "Unknown PDF"
            )
        )

        page = str(
            document.metadata.get(
                "page_number", "Unknown"
            )
        )

        pair = (source, page)

        if pair not in seen:
            seen.add(pair)

            references.append({
                "source": source,
                "page": page
            })

    return references


def list_indexed_documents() -> list[dict[str, str]]:
    """List unique uploaded PDFs stored in ChromaDB."""

    result = get_vector_store().get(
        include=["metadatas"]
    )

    metadatas = (
        result.get("metadatas", [])
        if isinstance(result, dict)
        else []
    )

    by_id: dict[str, dict[str, str]] = {}

    for metadata in metadatas or []:

        if not metadata:
            continue

        document_id = str(
            metadata.get("document_id", "")
        )

        if document_id and document_id not in by_id:

            by_id[document_id] = {
                "filename": str(
                    metadata.get(
                        "source", "Unknown PDF"
                    )
                ),
                "document_id": document_id,
            }

    return list(by_id.values())
