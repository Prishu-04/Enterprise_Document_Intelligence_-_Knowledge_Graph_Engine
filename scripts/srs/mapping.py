"""Maps requirements to the directory guide's sub-stages and paths."""
API = "apps/api/src/edi_api/"
RAG = "packages/rag/src/edi_rag/"
KG = "packages/knowledge_graph/src/edi_knowledge_graph/"
MODULE = {
    "api": API + "api/v1", "api.auth": API + "api/v1/endpoints/auth.py", "api.workspaces": API + "services",
    "api.documents": API + "api/v1/endpoints/documents.py", "api.topics": API + "api/v1/endpoints",
    "api.search": API + "api/v1/endpoints/search.py", "api.chat": API + "api/v1/endpoints/chat.py",
    "api.feedback": API + "api/v1/endpoints", "api.admin": API + "services",
    "platform.security": API + "core/security.py", "platform.storage": API + "services",
    "platform.jobs": "apps/worker/src/edi_worker", "platform.audit": API + "services",
    "platform.admin": "scripts", "platform.deletion": API + "services", "platform.ops": "infra",
    "platform.observability": API + "core/logging.py", "platform.data": "apps/api/alembic",
    "ml": "packages/ml", "ml.parsing": "packages/document_processing/src/edi_document_processing",
    "ml.chunking": RAG + "chunking", "ml.embeddings": RAG + "embeddings",
    "ml.topics": "packages/ml/src/edi_ml/topic_models", "ml.evaluation": "packages/ml/src/edi_ml/evaluation",
    "rag.indexing": RAG + "vector_store", "rag.retrieval": RAG + "retrieval", "rag.reranking": RAG + "reranking",
    "rag.answering": RAG + "generation", "rag.citations": RAG + "citations",
    "kg.extraction": KG + "extraction", "kg.query": KG + "traversal",
    "llm.provider": "packages/llm/src/edi_llm", "llm.providers": "packages/llm/src/edi_llm/providers",
    "llm.interface": "packages/llm/src/edi_llm/interfaces.py", "web.app": "apps/web/src", "all": "all",
}
SUPPORT = {"ML": "ML", "RAGKG": "RAG+KG", "BE": "Backend", "FE": "Frontend", "TEST": "System testing"}

# Primary sub-stage: where a requirement is first verified in full.
_GROUPS = {
    "ML-01": "FR-UPL-002 FR-UPL-004 FR-EXT-001 FR-EXT-002 FR-EXT-003 FR-EXT-004 DR-002 NFR-MNT-001",
    "ML-03": "FR-TOP-001 FR-TOP-002",
    "ML-04": "MLQ-001 MLQ-009 MLQ-011",
    "RAG-01": "FR-EXT-006",
    "RAG-02": "FR-IDX-001",
    "RAG-03": "FR-IDX-002 FR-IDX-003 FR-IDX-004 FR-SRCH-001 FR-SRCH-002 MLQ-002 MLQ-003",
    "RAG-04": "FR-SRCH-004",
    "RAG-05": "FR-CHAT-001 FR-CHAT-002 FR-CHAT-005 FR-CIT-001 FR-CIT-002 FR-CIT-003 FR-LLM-001 NFR-MNT-005 NFR-SEC-008 NFR-PRIV-001 MLQ-004 MLQ-005 MLQ-006 MLQ-007 MLQ-008",
    "KG-01": "FR-GRAPH-002 FR-GRAPH-003 FR-GRAPH-004",
    "KG-02": "FR-GRAPH-005 MLQ-010",
    "BE-01": "NFR-SEC-007 NFR-MNT-004 DR-001 DR-004 API-001 API-002 API-003 API-004 NFR-SEC-010",
    "BE-02": "FR-AUTH-001 FR-AUTH-002 FR-AUTH-003 FR-AUTH-004 FR-AUTH-005 FR-WS-001 FR-WS-002 FR-WS-003 FR-WS-004 FR-WS-005 FR-WS-006 NFR-SEC-001 NFR-SEC-002 NFR-SEC-003 NFR-SEC-004 NFR-SEC-005",
    "BE-03": "FR-UPL-001 FR-UPL-003 FR-UPL-005 FR-UPL-006 FR-DOC-002 FR-DOC-007 FR-CIT-004 FR-TOP-004 API-005",
    "BE-04": "FR-UPL-007 FR-DOC-001 FR-DOC-003 FR-DOC-004 FR-DOC-005 FR-DOC-006 FR-EXT-005 FR-TOP-003 FR-DEL-001 FR-DEL-002 FR-DEL-003 FR-DEL-004 DR-003 NFR-REL-001",
    "BE-05": "FR-SRCH-003 FR-CHAT-003 FR-CHAT-004 FR-CHAT-007 FR-FDBK-001 FR-FDBK-002",
    "BE-06": "FR-GRAPH-001 FR-GRAPH-006 FR-CHAT-006 NFR-SEC-006",
    "BE-07": "FR-AUD-001 FR-AUD-002 FR-ADM-001 FR-ADM-002 NFR-SEC-011 NFR-PRIV-003 NFR-OBS-001 NFR-OBS-002 NFR-OBS-003 NFR-REL-002 NFR-REL-003 NFR-BKP-001 NFR-BKP-003 NFR-BKP-004",
    "FE-02": "NFR-PRIV-002",
    "FE-03": "NFR-SEC-009",
    "FE-05": "FR-UI-001 FR-UI-002 NFR-ACC-001 NFR-ACC-002 NFR-USE-002 NFR-PORT-002",
}
PRIMARY = {rid: stage for stage, ids in _GROUPS.items() for rid in ids.split()}

def primary(x):
    if x["stage"] == "TEST":
        assert x["id"] not in PRIMARY, x["id"]
        return "System testing"
    return PRIMARY[x["id"]]
