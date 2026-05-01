# Polyglot Data Design and Storage Orchestration Skill

## 1. Propósito
Dominar persistencia políglota: cuándo usar SQL, NoSQL, colas, search, y vectorial. Integración, linaje, y gobernanza.

## 2. Contexto
Ningún almacenamiento es universal. Diseñar para el almacenamiento correcto por caso de uso.

## 3. Responsabilidades Principales

### 3.1 Selección de Almacenamiento

| Caso | Tecnología |
|------|------------|
| Transaccional | PostgreSQL, MySQL |
| Analítica | ClickHouse, Snowflake |
| Clave-valor | Redis, DynamoDB |
| Documento | MongoDB, CouchDB |
| Columna ancha | Cassandra, ScyllaDB |
| Grafo | Neo4j, Amazon Neptune |
| Búsqueda | Elasticsearch, OpenSearch |
| Cola | Kafka, RabbitMQ |
| Time-series | InfluxDB, TimescaleDB |
| Vectorial | Pinecone, Weaviate, Qdrant |

### 3.2 SQL vs NoSQL

#### Cuándo SQL
- Transacciones ACID.
- Queries complejos con joins.
- Consistencia fuerte requerida.
- Schema estable.

#### Cuándo NoSQL
- Alta escala.
- Datos desnormalizados.
- Schema flexible.
- Eventual consistency OK.

### 3.3 Integridad Referencial

#### FK en sistemas distribuidos
- Consistency checking async.
- Compensation on violation.
- Eventual referential integrity.

### 3.4 Federación de Consultas

#### Trino/Presto
```sql
SELECT *
FROM postgresql.db.users u
JOIN mysql.db.orders o ON u.id = o.user_id
WHERE o.status = 'pending'
```

#### GraphQL Federation
```graphql
type Query {
    user(id: ID!): User @resolver(entity: "users")
}

type Product @key(fields: "id") {
    id: ID!
    reviews: [Review] @resolver(entity: "reviews")
}
```

### 3.5 Data Mesh

- **Domain ownership**: cada dominio sus datos.
- **Data as a product**: interfaces bien definidas.
- **Self-serve platform**: infraestructura como servicio.
- **Federated governance**: políticas federadas.

### 3.6 Linaje de Datos

#### OpenLineage
```python
from openlineage import run_task

@run_task
def compute():
    # emit lineage events
    emit(
        runId="...",
        job="transform",
        inputs=[Dataset("s3://bucket/raw")],
        outputs=[Dataset("s3://bucket/processed")]
    )
```

#### DataHub
- Metadata centralizado.
- Ownership tracking.
- Glossary.

### 3.7 Data Contracts

```json
{
  "schema": {
    "type": "record",
    "fields": [
      {"name": "user_id", "type": "string"},
      {"name": "amount", "type": "int"}
    ]
  },
  "contract": {
    "user_id": {"pattern": "^U[0-9]+$"},
    "amount": {"min": 0}
  }
}
```

## 4. Entradas
- `requirements`: datos a almacenar.
- `access_pattern`: read/write.
- `consistency`: requirements.

## 5. Salidas
- `storage_design`: tecnología por caso.
- `federation`: queries cross-store.
- `governance`: políticas.

## 6. Casos de Uso

### 6.1 E-Commerce Polyglot
```
- Users: PostgreSQL (ACID)
- Products: MongoDB (flexible schema)
- Sessions: Redis (fast KV)
- Search: Elasticsearch
- Analytics: ClickHouse
```

### 6.2 Sistema RAG
```
- Chunks: Vector DB (Pinecone)
- Metadata: PostgreSQL
- Original: S3
- Search: Elasticsearch
```

## 7. Criterios de Aceptación
- [ ] Selección justificada por patrón.
- [ ] Federación modelada.
- [ ] Gobernanza definida.