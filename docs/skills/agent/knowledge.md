# Knowledge Base Skill - Base de Conocimiento

## 1. Propósito

Esta skill permite al agente almacenar, indexar y recuperar conocimiento de manera persistente. El agente debe mantener múltiples bases de conocimiento para diferentes dominios y contenidos, accesible mediante búsqueda vectorial y semántica.

## 2. Contexto

El agente necesita almacenar:
- Resultados de investigación web
- Documentación aprendida
- Preferencias del usuario
- Contexto de sesiones anteriores
- Datos sintéticos generados

## 3. Arquitectura de Almacenamiento

```
┌─────────────────────────────────────────────────────────────────┐
│                 KNOWLEDGE BASE ARCHITECTURE                      │
└─────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────┐
│         FRONTEND API               │
│  • Save / Retrieve / Search        │
│  • Query Language                 │
└────────────────────────────────────┘
              │
              ▼
┌────────────────────────────────────┐
│         STORAGE LAYER              │
│  ┌──────────┐ ┌───────────┐       │
│  │  Vector  │ │ Document  │       │
│  │  Store   │ │  Store    │       │
│  │(Pinecone)│ │ (Postgres)│       │
│  └──────────┘ └───────────┘       │
└────────────────────────────────────┘
              │
              ▼
┌────────────────────────────────────┐
│        INDEX LAYER                 │
│  • Full-text index                │
│  • Semantic index                │
│  • Hybrid search                 │
└────────────────────────────────────┘
```

## 4. Componentes Principales

### 4.1 Document Store

```python
class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    content = Column(Text, nullable=False)
    content_hash = Column(String(64), unique=True, index=True)
    title = Column(String(500))
    summary = Column(Text)
    
    # Metadatos
    source_type = Column(String(50))  # "web", "manual", "synthetic"
    source_url = Column(String(2000))
    source_provider = Column(String(50))  # "gemini", "openai", etc.
    
    # Clasificación
    category = Column(String(100), index=True
    tags = Column(JSONB, default=list)
    language = Column(String(10))
    
    # Embeddings
    embedding = Column(Vector(1536))  # Dimensionalidad configurable
    
    # Metadata
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    version = Column(Integer, default=1)
    
    # Estado
    is_deleted = Column(Boolean, default=False)
    metadata = Column(JSONB, default=dict)
```

### 4.2 Knowledge Base Collection

```python
class KnowledgeCollection(Base):
    __tablename__ = "knowledge_collections"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(200), unique=True, nullable=False)
    description = Column(Text)
    
    # Configuración
    embedding_model = Column(String(100))
    embedding_dimension = Column(Integer)
    vectorizer = Column(String(50))  # "default", "bm25", "hybrid"
    
    # Aislamiento
    owner_id = Column(String(100), index=True)
    is_public = Column(Boolean, default=False)
    
    # Métricas
    document_count = Column(Integer, default=0)
    last_indexed_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
```

### 4.3 Vector Store Integration

```python
class VectorStore:
    def __init__(
        self,
        provider: str = "pgvector",  # "pinecone", "weaviate", "qdrant"
        collection_name: str = "default",
        dimension: int = 1536
    ):
        self.providers = {
            "pgvector": PGVectorStore(dimension),
            "pinecone": PineconeStore(collection_name),
            "weaviate": WeaviateStore(collection_name),
            "qdrant": QdrantStore(collection_name),
        }
        self.current = self.providers.get(provider)
    
    async def upsert(
        self,
        id: str,
        embedding: list[float],
        metadata: dict = None
    ):
        await self.current.upsert(id, embedding, metadata)
    
    async def search(
        self,
        query_embedding: list[float],
        top_k: int = 10,
        filters: dict = None
    ) -> list[SearchResult]:
        return await self.current.search(
            query_embedding,
            top_k=top_k,
            filters=filters
        )
    
    async def delete(self, ids: list[str]):
        await self.current.delete(ids)
```

### 4.4 Document Manager

```python
class KnowledgeManager:
    def __init__(
        self,
        provider: BaseLLMProvider,
        vector_store: VectorStore,
        db_session: Session
    ):
        self.provider = provider
        self.vector_store = vector_store
        self.db = db_session
    
    async def save(
        self,
        content: str,
        collection: str = "default",
        metadata: dict = None,
        generate_embedding: bool = True
    ) -> KnowledgeDocument:
        """Guarda documento en knowledge base"""
        
        # Generar embedding si es necesario
        embedding = None
        if generate_embedding:
            embedding = await self.provider.get_embedding(
                text=content,
                model="text-embedding-3-small"
            )
        
        # Calcular hash para deduplicación
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # Verificar si ya existe (evitar duplicados)
        existing = self.db.query(KnowledgeDocument).filter_by(
            content_hash=content_hash,
            is_deleted=False
        ).first()
        
        if existing:
            existing.version += 1
            existing.updated_at = datetime.utcnow()
            self.db.commit()
            return existing
        
        # Crear nuevo documento
        doc = KnowledgeDocument(
            content=content,
            content_hash=content_hash,
            embedding=embedding,
            source_type=metadata.get("source_type") if metadata else None,
            source_url=metadata.get("source_url") if metadata else None,
            category=metadata.get("category") if metadata else None,
            tags=metadata.get("tags", []) if metadata else [],
            metadata=metadata or {}
        )
        
        self.db.add(doc)
        self.db.commit()
        
        # Indexar en vector store
        if embedding:
            await self.vector_store.upsert(
                id=str(doc.id),
                embedding=embedding,
                metadata={
                    "content": content[:500],  # Truncar para metadata
                    "category": doc.category,
                    "tags": doc.tags
                }
            )
        
        return doc
    
    async def retrieve(
        self,
        query: str,
        collection: str = "default",
        limit: int = 10,
        filters: dict = None
    ) -> list[KnowledgeDocument]:
        """Recupera documentos relacionados"""
        
        # Generar embedding de query
        query_embedding = await self.provider.get_embedding(
            text=query,
            model="text-embedding-3-small"
        )
        
        # Buscar en vector store
        vector_results = await self.vector_store.search(
            query_embedding=query_embedding,
            top_k=limit,
            filters=filters
        )
        
        # Obtener documentos completos
        doc_ids = [r.id for r in vector_results]
        documents = self.db.query(KnowledgeDocument).filter(
            KnowledgeDocument.id.in_([UUID(id) for id in doc_ids])
        ).all()
        
        # Ordenar por relevancia
        id_to_score = {r.id: r.score for r in vector_results}
        documents.sort(key=lambda d: id_to_score.get(str(d.id), 0), reverse=True)
        
        return documents
    
    async def search_text(
        self,
        query: str,
        collection: str = "default",
        limit: int = 10
    ) -> list[KnowledgeDocument]:
        """Búsqueda por texto exacto"""
        
        documents = self.db.query(KnowledgeDocument).filter(
            KnowledgeDocument.is_deleted == False,
            KnowledgeDocument.content.ilike(f"%{query}%")
        ).limit(limit).all()
        
        return documents
    
    async def search_hybrid(
        self,
        query: str,
        collection: str = "default",
        limit: int = 10,
        semantic_weight: float = 0.7
    ) -> list[KnowledgeDocument]:
        """Combina búsqueda vectorial y textual"""
        
        # Búsqueda semántica
        semantic_docs = await self.retrieve(query, collection, limit)
        semantic_scores = {str(d.id): 0.7 for d in semantic_docs}
        
        # Búsqueda textual
        text_docs = await self.search_text(query, collection, limit)
        text_scores = {str(d.id): 0.3 for d in text_docs}
        
        # Combinar scores
        all_docs = {**semantic_scores, **text_scores}
        
        # Ordenar
        sorted_ids = sorted(all_docs.keys(), key=lambda x: all_docs[x], reverse=True)
        
        # Devolver documentos
        all_docs_objs = {str(d.id): d for d in semantic_docs + text_docs}
        
        return [all_docs_objs[id] for id in sorted_ids[:limit]]
    
    async def delete(
        self,
        document_ids: list[str]
    ) -> int:
        """Soft delete de documentos"""
        
        count = self.db.query(KnowledgeDocument).filter(
            KnowledgeDocument.id.in_([UUID(id) for id in document_ids])
        ).update(
            {KnowledgeDocument.is_deleted: True},
            synchronize_session=False
        )
        
        self.db.commit()
        
        # Eliminar de vector store
        await self.vector_store.delete(document_ids)
        
        return count
    
    async def update(
        self,
        document_id: str,
        content: str = None,
        metadata: dict = None
    ) -> KnowledgeDocument:
        """Actualiza documento"""
        
        doc = self.db.query(KnowledgeDocument).filter_by(
            id=UUID(document_id)
        ).first()
        
        if not doc:
            raise DocumentNotFoundError(document_id)
        
        if content and content != doc.content:
            doc.content = content
            doc.content_hash = hashlib.sha256(content.encode()).hexdigest()
            doc.version += 1
            
            # Regenerar embedding
            doc.embedding = await self.provider.get_embedding(
                text=content,
                model="text-embedding-3-small"
            )
            
            # Actualizar vector store
            await self.vector_store.upsert(
                id=str(doc.id),
                embedding=doc.embedding,
                metadata={"content": content[:500], "tags": doc.tags}
            )
        
        if metadata:
            for key, value in metadata.items():
                setattr(doc, key, value)
        
        doc.updated_at = datetime.utcnow()
        self.db.commit()
        
        return doc
```

### 4.5 Embedding Provider

```python
class EmbeddingProvider:
    def __init__(self, provider: BaseLLMProvider):
        self.provider = provider
        self.models = {
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072,
            "text-embedding-ada-002": 1536,
        }
    
    async def get_embedding(
        self,
        text: str,
        model: str = "text-embedding-3-small"
    ) -> list[float]:
        """Obtiene embedding para texto"""
        if model not in self.models:
            model = "text-embedding-3-small"
        
        # Truncar si es necesario (model input limit)
        max_chars = 8000
        if len(text) > max_chars:
            text = text[:max_chars]
        
        # Usar provider
        result = await self.provider.get_embedding(text)
        
        return result
    
    async def get_embeddings_batch(
        self,
        texts: list[str],
        model: str = "text-embedding-3-small"
    ) -> list[list[float]]:
        """Embedding para batch de textos"""
        return await asyncio.gather(
            *[self.get_embedding(t, model) for t in texts]
        )
```

## 5. Entradas Esperadas

- `content`: texto a guardar
- `collection`: nombre de colección
- `metadata`: metadatos adicionales
- `query`: para búsqueda
- `filters`: filtros opcionales

## 6. Salidas Esperadas

- `documents`: lista de KnowledgeDocument
- `total`: total encontrado
- `scores`: relevancia por documento

## 7. Casos de Uso

### 7.1 Guardar Resultado de Investigación

```python
# Después de investigación web
result = {
    "title": "Latest AI Trends 2026",
    "content": long_content,
    "source_url": "https://...",
    "category": "research",
    "tags": ["AI", "2026", "trends"]
}

doc = await kb.save(
    content=result["content"],
    collection="research",
    metadata={
        "title": result["title"],
        "source_type": "web",
        "source_url": result["source_url"],
        "category": result["category"],
        "tags": result["tags"]
    }
)

print(f"Saved document {doc.id}")
```

### 7.2 Buscar en Knowledge Base

```python
# Buscar información previamente aprendida
results = await kb.retrieve(
    query="qué sabe el agente sobre Python async",
    collection="learned",
    limit=5
)

for doc in results:
    print(f"Found: {doc.content[:200]}...")
```

### 7.3 Búsqueda Híbrida

```python
# Combinar vector + text search
results = await kb.search_hybrid(
    query="mejores prácticas de seguridad",
    collection="best_practices",
    limit=10
)
```

## 8. Colecciones Predefinidas

| Colección | Propósito | Acceso |
|----------|----------|--------|
| `learned` | Conocimientos aprendidos del usuario | Dueño |
| `research` | Resultados de investigación web | Dueño |
| `docs` | Documentación procesada | Compartido |
| `preferences` | Preferencias del usuario | Dueño |
| `context` | Contexto de conversaciones | Temporal |
| `synthetic` | Datos sintéticos generador | Dueño |

## 9. Indexación y Búsqueda

### 9.1 Indexación Automática

```python
class AutoIndexer:
    def __init__(self, kb: KnowledgeManager):
        self.kb = kb
        self.pending = asyncio.Queue()
    
    async def schedule_indexing(self, doc_id: str):
        """Agenda indexing asíncrono"""
        await self.pending.put(doc_id)
    
    async def process_queue(self):
        """Procesa queue de indexación"""
        while not self.pending.empty():
            doc_id = await self.pending.get()
            # Re-indexar documento
```

### 9.2 Re-indexación por Eventos

```python
# Re-indexar cuando cambia documento fuente
async def on_document_update(doc: KnowledgeDocument):
    # Regenerar embedding
    new_embedding = await embedding_provider.get_embedding(doc.content)
    
    # Actualizar vector store
    await vector_store.upsert(
        id=str(doc.id),
        embedding=new_embedding
    )
```

## 10. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| DUPLICATE_CONTENT | Contenido ya existe | Usar versión existente |
| COLLECTION_NOT_FOUND | Colección no existe | Crear nueva |
| EMBEDDING_FAILED | Error al generar embedding | Reintentar con otro modelo |
| VECTOR_STORE_ERROR | Error de índice | Fallback a text search |

## 11. Métricas

| Métrica | Descripción |
|---------|-------------|
| `kb_documents_total` | Total documentos |
| `kb_embeddings_total` | Total embeddings |
| `kb_searches_total` | Total búsquedas |
| `kbavg_retrieval_latency` | Latencia promedio |
| `kb_deduplication_rate` | Tasa de deduplicación |

## 12. Metadatos de Skill

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: vector stores, llm providers
- **Tags**: knowledge, storage, vectors, retrieval, rag