# Integración con Base de Datos - Especificación Extensa

## 1. Introducción

### 1.1 Propósito

Este documento establece la especificación completa de la capa de persistencia de AgentCloud. La base de datos almacena conversaciones, sesiones, mensajes y metadatos de operación. La integración usa SQLAlchemy en Python.

### 1.2 Arquitectura de Datos

```
┌─────────────────────────────────────────────────────────────────┐
│                     gRPC SERVER (Python)                          │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │               Capa de Persistencia                            │   │
│  │  ┌───────────────────────────────────────────────────────┐    │   │
│  │  │         SQLAlchemy ORM                                │    │   │
│  │  │  • Session management                               │    │   │
│  │  │  • Transaction control                           │    │   │
│  │  │  • Connection pooling                            │    │   │
│  │  └───────────────────────────────────────────────────────┘    │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                              │                                     │
│                              ▼                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                 PostgreSQL                                    │   │
│  │  • Conversaciones                                          │   │
│  │  • Mensajes                                                │   │
│  │  • Sesiones                                                │   │
│  │  • Metadatos                                               │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Modelo de Datos

### 2.1 Diagrama de Entidades

```
┌──────────────┐       ┌──────────────┐
│   Session    │───────►│ Conversation│
└──────────────┘  1:N  └──────┬───────┘
                               │ 1:N
                               ▼
                         ┌──────────────┐
                         │   Message    │
                         └──────────────┘

┌──────────────┐       ┌──────────────┐
│ ImageAnalysis │◄──────│  Conversation│
└──────────────┘       └──────────────┘
```

### 2.2 Tabla: sessions

```sql
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id VARCHAR(128) NOT NULL UNIQUE,
    user_id VARCHAR(256),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_accessed_at TIMESTAMP NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP,
    metadata JSONB,
    
    CONSTRAINT session_id_pattern 
        CHECK (session_id ~ '^[a-zA-Z0-9-_]{1,128}$')
);

CREATE INDEX idx_sessions_session_id ON sessions(session_id);
CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at) 
    WHERE expires_at IS NOT NULL;
```

### 2.3 Tabla: conversations

```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES sessions(id),
    title VARCHAR(500),
    model_used VARCHAR(100),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB,

    CONSTRAINT fk_conversation_session 
        FOREIGN KEY (session_id) REFERENCES sessions(id)
);

CREATE INDEX idx_conversations_session_id ON conversations(session_id);
CREATE INDEX idx_conversations_updated_at ON conversations(updated_at);
```

### 2.4 Tabla: messages

```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id),
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    tokens_used INTEGER,
    model VARCHAR(100),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB,

    CONSTRAINT fk_message_conversation 
        FOREIGN KEY (conversation_id) REFERENCES conversations(id),
    CONSTRAINT role_check CHECK (role IN ('user', 'assistant', 'system'))
);

CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_created_at ON messages(created_at);
```

### 2.5 Tabla: image_analyses

```sql
CREATE TABLE image_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id),
    image_path VARCHAR(1000),
    image_url VARCHAR(1000),
    prompt TEXT NOT NULL,
    result TEXT NOT NULL,
    model VARCHAR(100),
    image_size VARCHAR(50),
    tokens_used INTEGER,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB,

    CONSTRAINT fk_image_session 
        FOREIGN KEY (session_id) REFERENCES sessions(id)
);

CREATE INDEX idx_image_analyses_session_id ON image_analyses(session_id);
CREATE INDEX idx_image_analyses_created_at ON image_analyses(created_at);
```

---

## 3. Modelos SQLAlchemy

### 3.1 Session Model

```python
class Session(Base):
    __tablename__ = 'sessions'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id = Column(String(128), unique=True, nullable=False)
    user_id = Column(String(256))
    created_at = Column(DateTime, default=datetime.utcnow)
    last_accessed_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    metadata = Column(JSONB)
    
    conversations = relationship("Conversation", back_populates="session")
    
    __table_args__ = (
        CheckConstraint(
            "session_id ~ '^[a-zA-Z0-9-_]{1,128}$'",
            name='session_id_pattern'
        ),
    )
```

### 3.2 Conversation Model

```python
class Conversation(Base):
    __tablename__ = 'conversations'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey('sessions.id'))
    title = Column(String(500))
    model_used = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata = Column(JSONB)
    
    session = relationship("Session", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation")
```

### 3.3 Message Model

```python
class Message(Base):
    __tablename__ = 'messages'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey('conversations.id'))
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    tokens_used = Column(Integer)
    model = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSONB)
    
    conversation = relationship("Conversation", back_populates="messages")
    
    __table_args__ = (
        CheckConstraint(
            "role IN ('user', 'assistant', 'system')",
            name='role_check'
        ),
    )
```

---

## 4. Repository Pattern

### 4.1 ChatRepository

```python
class ChatRepository:
    
    def create_session(self, session_id: str, user_id: str = None) -> Session:
        session = Session(
            session_id=session_id,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(days=30)
        )
        self.db.add(session)
        self.db.commit()
        return session
    
    def get_or_create_session(self, session_id: str, user_id: str = None) -> Session:
        session = self.db.query(Session).filter_by(session_id=session_id).first()
        if not session:
            session = self.create_session(session_id, user_id)
        session.last_accessed_at = datetime.utcnow()
        self.db.commit()
        return session
    
    def create_conversation(self, session_id: UUID, title: str = None) -> Conversation:
        conversation = Conversation(
            session_id=session_id,
            title=title
        )
        self.db.add(conversation)
        self.db.commit()
        return conversation
    
    def create_message(
        self, 
        conversation_id: UUID, 
        role: str, 
        content: str,
        metadata: dict = None
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            metadata=metadata or {}
        )
        self.db.add(message)
        
        # Update conversation timestamp
        conv = self.db.query(Conversation).get(conversation_id)
        conv.updated_at = datetime.utcnow()
        
        self.db.commit()
        return message
```

---

## 5. Connection Pool

### 5.1 Configuración

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    "postgresql://user:password@host:5432/agentcloud",
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False
)
```

### 5.2 Parámetros de Pool

| Parámetro | Valor | Descripción |
|----------|-------|-------------|
| `pool_size` | 10 | Conexiones mínimas |
| `max_overflow` | 20 | Conexiones adicionales |
| `pool_pre_ping` | true | Verificar conexión antes de usar |
| `pool_recycle` | 3600s | Reciclar conexiones |
| `echo` | false | SQL logging |

---

## 6. Transacciones

### 6.1 Unit of Work

```python
class UnitOfWork:
    
    def __init__(self, session_factory):
        self.session_factory = session_factory
    
    def __enter__(self):
        self.session = self.session_factory()
        return self
    
    def __exit__(self, exc_type, exc_val, tb):
        if exc_type:
            self.session.rollback()
        else:
            self.session.commit()
        self.session.close()
```

### 6.2 Uso

```python
with UnitOfWork(session_factory) as uow:
    session = uow.get_session("user-123")
    conversation = uow.create_conversation(session.id)
    uow.add_message(conversation.id, "user", "Hola")
    uow.add_message(conversation.id, "assistant", "Hola!")
# commit automático
```

---

## 7. Índices y Performance

### 7.1 Índices

| Tabla | Índice | Tipo | Propósito |
|-------|--------|------|----------|
| sessions | session_id | Hash | Lookup por session_id |
| sessions | expires_at | B-tree | Expiración |
| conversations | session_id | B-tree | Liste sesiones |
| conversations | updated_at | B-tree | Ordenamiento |
| messages | conversation_id | B-tree | Liste mensajes |
| messages | created_at | B-tree | Ordenamiento |

### 7.2 Análisis de Queries

**Query 1: Obtener conversación** (target: < 10ms)

```sql
SELECT c.* 
FROM conversations c
JOIN sessions s ON c.session_id = s.id
WHERE s.session_id = $1
ORDER BY c.updated_at DESC
LIMIT 1;
```

**Query 2: Listar mensajes** (target: < 50ms)

```sql
SELECT m.*
FROM messages m
WHERE m.conversation_id = $1
ORDER BY m.created_at ASC;
```

---

## 8. Migraciones

### 8.1 Flyway / Alembic

```python
# Alembic env.py
def run_migrations_online():
    configuration = config.get_section(config.config_ini_section)
    connectable = create_engine(configuration['sqlalchemy.url'])
    
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )
        
        with context.begin_transaction():
            context.run_migrations()
```

### 8.2 Version File

```python
"""create_sessions_table

Revision ID: 001
Create Date: 2024-01-15
"""
from alembic import op

revision = '001'
down_revision = None
branch = None
depends_on = None

def upgrade():
    op.create_table('sessions', ...)

def downgrade():
    op.drop_table('sessions')
```

---

## 9. Health Check

### 9.1 Database Health

```python
def check_database_health() -> dict:
    try:
        result = db.execute("SELECT 1").fetchone()
        return {"status": "healthy" if result else "unhealthy"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
```

### 9.2 Connection Status

```python
def get_connection_status() -> dict:
    pool = engine.pool
    return {
        "pool_size": pool.size(),
        "checked_in": pool.checkedin(),
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow()
    }
```

---

## 10. Backup y Recovery

### 10.1 Backup Strategy

| Tipo | Frecuencia | Retention |
|------|------------|-----------|
| Full backup | Daily | 30 days |
| Incremental | Hourly | 7 days |
| WAL archiving | Continuous | 30 days |

### 10.2 Point-in-Time Recovery

```
Base backup: 2024-01-15 00:00
WAL replay: until 2024-01-15 10:30
Recovery point: 2024-01-15 10:30
```

---

## 11. Métricas

### 11.1 Métricas de Base de Datos

| Métrica | Tipo | Descripción |
|--------|------|-------------|
| `db_connections_active` | Gauge | Conexiones activas |
| `db_connections_idle` | Gauge | Conexiones inactivas |
| `db_query_duration_seconds` | Histogram | Duración de queries |
| `db_transaction_total` | Counter | Transacciones |

### 11.2 Monitoring

```python
from sqlalchemy import event

@event.listens_for(Engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    conn.info.setdefault('query_start_time', []).append(time.time())

@event.listens_for(Engine, "after_cursor_execute")
def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    total = time.time() - conn.info['query_start_time'].pop()
    metrics.histogram('db_query_duration_seconds').observe(total)
```

---

## 12. Troubleshooting

### 12.1 Problemas Comunes

| Problema | Causa | Solución |
|----------|------|----------|
| Connection timeout | Pool agotado | Aumentar pool_size |
| Slow queries | Missing index | Añadir índice |
| Lock contention | Transacciones largas | Optimizar queries |
| Connection leak | Sin close() | Usar context manager |

### 12.2 Debug Queries

```python
# Ver queries lentos
import logging
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
```

---

## 13. Referencias

- [Architecture](./overview/architecture.md)
- [Entities](./schemas/entities.md)