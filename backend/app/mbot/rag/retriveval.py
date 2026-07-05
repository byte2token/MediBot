import logging
import os
from functools import lru_cache
from pathlib import Path

from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import FastEmbedSparse, QdrantVectorStore, RetrievalMode
from qdrant_client import QdrantClient
from qdrant_client.models import FieldCondition, Filter, MatchValue

logger = logging.getLogger(__name__)

_DEFAULT_QDRANT_LOCAL_PATH = str(Path(__file__).parents[3] / "data" / "qdrant_local")

SYSTEM_PROMPT = """You are MediBot, an internal knowledge assistant for MediAssist Health Network.
Answer questions using ONLY the information provided in the context below.
Do not reveal, guess, or infer information that is not explicitly stated in the context.
If the answer is not in the context, say: "I don't have that information in the documents available to you."
Be concise, accurate, and professional.

Context:
{context}"""


# ---------------------------------------------------------------------------
# Singletons — built once at first call, shared across all parallel requests
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _get_vectorstore_client():
    """
    Initialised once per process. QdrantClient, embedding model and sparse
    model are expensive — sharing them avoids reloading on every request.
    """
    mode = os.getenv("QDRANT_MODE", "local")
    collection = os.getenv("QDRANT_COLLECTION", "medibot")

    if mode == "remote":
        client = QdrantClient(
            url=os.getenv("QDRANT_URL", "http://localhost:6333"),
            api_key=os.getenv("QDRANT_API_KEY"),
        )
    else:
        client = QdrantClient(
            path=os.getenv("QDRANT_LOCAL_PATH", _DEFAULT_QDRANT_LOCAL_PATH),
        )

    embedding = HuggingFaceEmbeddings(
        model_name=os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
        model_kwargs={"device": os.getenv("EMBEDDING_DEVICE", "cpu")},
        encode_kwargs={"normalize_embeddings": True},
    )
    sparse = FastEmbedSparse(
        model_name=os.getenv("SPARSE_MODEL", "Qdrant/bm25"),
        batch_size=int(os.getenv("SPARSE_BATCH_SIZE", "32")),
    )

    logger.info("Vectorstore initialised [%s mode, collection=%s]", mode, collection)
    return QdrantVectorStore(
        client=client,
        collection_name=collection,
        embedding=embedding,
        sparse_embedding=sparse,
        retrieval_mode=RetrievalMode.HYBRID,
    )


@lru_cache(maxsize=1)
def _get_llm():
    """Initialised once per process — ChatGroq is a stateless HTTP client."""
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0")),
    )


# ---------------------------------------------------------------------------
# RBAC filter — enforced at the Qdrant query layer, not after retrieval
# ---------------------------------------------------------------------------

def _role_filter(role):
    return Filter(
        must=[
            FieldCondition(
                key="metadata.access_roles",
                match=MatchValue(value=role),
            )
        ]
    )


# ---------------------------------------------------------------------------
# Retriever factory
# ---------------------------------------------------------------------------

def get_retriever(role):
    """Hybrid retriever scoped to the given role via RBAC metadata filter."""
    return _get_vectorstore_client().as_retriever(
        search_kwargs={
            "k": int(os.getenv("RETRIEVER_TOP_K", "5")),
            "filter": _role_filter(role),
        }
    )


def get_ranking_retriever(role):
    """
    Hybrid retriever with cross-encoder reranking and RBAC filter.
    Fetches a broader candidate set (k=10) then reranks down to top_n=3.
    Downloads ~270 MB cross-encoder model on first run.
    """
    cross_encoder = HuggingFaceCrossEncoder(
        model_name=os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2"),
    )
    reranker = CrossEncoderReranker(
        model=cross_encoder,
        top_n=int(os.getenv("RERANKER_TOP_N", "3")),
    )
    broad_retriever = _get_vectorstore_client().as_retriever(
        search_kwargs={
            "k": int(os.getenv("RERANKER_FETCH_K", "10")),
            "filter": _role_filter(role),
        }
    )
    return ContextualCompressionRetriever(
        base_compressor=reranker,
        base_retriever=broad_retriever,
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def get_rag_chain(role):
    """
    Builds and caches a full RAG chain per role (max 5 chains for 5 roles).
    100 parallel requests for the same role all share the same chain instance.
    """
    logger.info("Building RAG chain for role '%s'", role)
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
    ])
    qa_chain = create_stuff_documents_chain(_get_llm(), prompt)
    return create_retrieval_chain(get_retriever(role), qa_chain)


def rag_answer(question, role):
    """Invoke the cached chain for the given role and return the answer string."""
    result = get_rag_chain(role).invoke({"input": question})
    return result["answer"]
