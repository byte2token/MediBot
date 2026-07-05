import logging
import os
from pathlib import Path

from docling.chunking import HybridChunker
from docling.document_converter import DocumentConverter
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import FastEmbedSparse, QdrantVectorStore, RetrievalMode
from transformers import AutoTokenizer

logger = logging.getLogger(__name__)

# Computed path defaults — used only when env vars are absent
_DEFAULT_DATA_DIR = str(Path(__file__).parents[3] / "data" / "mediassist_pdf")
_DEFAULT_QDRANT_LOCAL_PATH = str(Path(__file__).parents[3] / "data" / "qdrant_local")

COLLECTION_ACCESS = {
    "general": ["doctor", "nurse", "billing_executive", "technician", "admin"],
    "clinical": ["doctor", "admin"],
    "nursing": ["nurse", "doctor", "admin"],
    "billing": ["billing_executive", "admin"],
    "equipment": ["technician", "admin"],
}


# ---------------------------------------------------------------------------
# Embeddings
# ---------------------------------------------------------------------------

def _dense_embeddings():
    return HuggingFaceEmbeddings(
        model_name=os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
        model_kwargs={"device": os.getenv("EMBEDDING_DEVICE", "cpu")},
        encode_kwargs={"normalize_embeddings": True},
    )


def _sparse_embeddings():
    return FastEmbedSparse(
        model_name=os.getenv("SPARSE_MODEL", "Qdrant/bm25"),
        batch_size=int(os.getenv("SPARSE_BATCH_SIZE", "32")),
    )


# ---------------------------------------------------------------------------
# Qdrant kwargs — local (default) or remote
# ---------------------------------------------------------------------------

def _qdrant_local_kwargs():
    return {
        "path": os.getenv("QDRANT_LOCAL_PATH", _DEFAULT_QDRANT_LOCAL_PATH),
        "collection_name": os.getenv("QDRANT_COLLECTION", "medibot"),
    }


def _qdrant_remote_kwargs():
    return {
        "url": os.getenv("QDRANT_URL", "http://localhost:6333"),
        "api_key": os.getenv("QDRANT_API_KEY"),
        "collection_name": os.getenv("QDRANT_COLLECTION", "medibot"),
    }


def _qdrant_kwargs():
    if os.getenv("QDRANT_MODE", "local") == "remote":
        return _qdrant_remote_kwargs()
    return _qdrant_local_kwargs()


# ---------------------------------------------------------------------------
# Phase 1 — Discovery
# ---------------------------------------------------------------------------

def load_docs():
    data_dir = Path(os.getenv("MEDIASSIST_PDF_DIR", _DEFAULT_DATA_DIR))
    sources = []
    for collection, roles in COLLECTION_ACCESS.items():
        coll_dir = data_dir / collection
        if not coll_dir.exists():
            logger.warning("Missing collection dir: %s", coll_dir)
            continue
        for path in sorted(coll_dir.iterdir()):
            if path.suffix.lower() in (".pdf", ".md"):
                sources.append({"path": path, "collection": collection, "access_roles": roles})
    logger.info("Found %d documents", len(sources))
    return sources


# ---------------------------------------------------------------------------
# Phase 2 — Parse + hierarchical chunking
# ---------------------------------------------------------------------------

def _make_chunker():
    model = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    max_tokens = int(os.getenv("CHUNK_MAX_TOKENS", "512"))
    hf_tok = AutoTokenizer.from_pretrained(model)
    tokenizer = HuggingFaceTokenizer(tokenizer=hf_tok, max_tokens=max_tokens)
    return HybridChunker(tokenizer=tokenizer)


def _chunk_type(chunk):
    if chunk.meta and chunk.meta.doc_items:
        label = str(chunk.meta.doc_items[0].label)
        if "section_header" in label or "title" in label:
            return "heading"
        if "table" in label:
            return "table"
        if "code" in label:
            return "code"
    return "text"


def split(sources):
    from langchain_core.documents import Document

    converter = DocumentConverter()
    chunker = _make_chunker()
    documents = []

    for source in sources:
        logger.info("Parsing %s", source["path"].name)
        try:
            doc = converter.convert(str(source["path"])).document
            for chunk in chunker.chunk(doc):
                headings = chunk.meta.headings or []
                section_title = (
                    headings[-1] if headings
                    else source["path"].stem.replace("_", " ").title()
                )
                documents.append(Document(
                    page_content=chunker.contextualize(chunk),
                    metadata={
                        "source_document": source["path"].name,
                        "collection": source["collection"],
                        "access_roles": source["access_roles"],
                        "section_title": section_title,
                        "chunk_type": _chunk_type(chunk),
                    },
                ))
        except Exception:
            logger.exception("Failed to parse %s", source["path"].name)

    logger.info("Produced %d chunks", len(documents))
    return documents


# ---------------------------------------------------------------------------
# Phase 3 — Ingest into Qdrant (hybrid: dense + sparse)
# ---------------------------------------------------------------------------

def ingest(chunks):
    if not chunks:
        logger.warning("No chunks to ingest")
        return

    mode = os.getenv("QDRANT_MODE", "local")
    collection = os.getenv("QDRANT_COLLECTION", "medibot")
    kwargs = _qdrant_kwargs()

    QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=_dense_embeddings(),
        sparse_embedding=_sparse_embeddings(),
        retrieval_mode=RetrievalMode.HYBRID,
        **kwargs,
    )

    logger.info(
        "Indexed %d chunks into '%s' [%s mode] — dense + sparse vectors stored",
        len(chunks), collection, mode,
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def initialize():
    logger.info("Initializing RAG system...")
    sources = load_docs()
    logger.info("Loaded %d source documents", len(sources))
    chunks = split(sources)
    logger.info("Produced %d chunks", len(chunks))
    ingest(chunks)
    logger.info("RAG system initialized successfully.")
