# Semantic Duality Skill - Modelado de Dualidad Semántica

## 1. Propósito
Analizar el modelo de datos transaccional y diseñar su proyección semántica, determinando estrategias de enriquecimiento, selección de embeddings y políticas de re-indexado.

## 2. Contexto
Esta skill es el fundamento para construir sistemas de búsqueda semántica sobre bases de datos transaccionales. Se posiciona como la primera etapa en arquitecturas RAG sobre datos estructurados.

## 3. Responsabilidades Principales

### 3.1 Análisis del Modelo Transaccional
- Extraer entidades, relaciones y atributos del schema de la base de datos.
- Identificar claves primarias, foráneas y restricciones de integridad.
- Detectar cardinalidad y patrones de acceso (OLTP vs OLAP).

### 3.2 Diseño de Proyección Semántica
- Mapping entre entidades relacionales y documentos semánticos.
- Definición de campos enriquecidos vs. campos verbatim.
- Determinación de granularidad (fila, documento, agregado).

### 3.3 Estrategia de Enriquecimiento de Texto
- Para cada entidad, determinar:
  - **Textos fuente**: campos que contiene texto/nombre/descripción.
  - **Texto generado**: resúmenes, keywords, embeddings de metadatos.
  - **Texto compuesto**: combinación estructurada para embedding.
- Seleccionar técnica de enrichment:
  - Plantillas de descripción.
  - Extraer statements RDF.
  - Genéricos de LLM para contexto.

### 3.4 Selección de Modelo de Embedding
- Dimensionalidad apropiada al caso de uso:
  - **Dim-128** (all-MiniLM-L6-v2): búsqueda近似, baja latencia.
  - **Dim-384** (text-embedding-3-small): balance calidad/rendimiento.
  - **Dim-1536** (text-embedding-ada-002): máxima discriminación.
  - **Dimensionalidad nativa** de la base vectorial (Pinecone, Weaviate, Qdrant).
- Considerar multilingual vs. monolingüe.
- Embedding de metadatos vs. solo texto.

### 3.5 Política de Re-Indexado
- Identificar campos que requieren re-indexado ante cambios:
  - **Crítico**: cualquier campo usado en embedding.
  - **Derivado**: campos que dependen del campo crítico.
  - **Estático**: campos que no invalidan índice.
- Definir triggers y cadencia de re-indexado.

## 4. Entradas Esperadas
- `schema` (DDL de la base de datos).
- `sample_data` (muestra representativa).
- `use_case` (búsqueda, RAG, similitud).
- `constraints` (latencia máx, dimensionalidad, idioma).

## 5. Salidas Esperadas
- `entity_mapping`: mapeo entidad → documento semántico.
- `enrichment_strategy`: técnica por entidad.
- `embedding_config`: modelo, dimensionalidad, pooling.
- `reindex_policy`: campos, triggers, cadencia.

## 6. Flujo Operativo

```
1. Parsear schema y extraer entidades
2. Analizar patrones de acceso y cardinalidad
3. Diseñar estructura de documento semántico
4. Definir estrategia de enrichment por campo
5. Seleccionar embedding según constraints
6. Establecer política de re-indexado
7. Generar output con justificación técnica
```

## 7. Reglas de Comportamiento

### 7.1 Reglas de Mapping
- Toda entidad debe tener al menos un campo para embedding.
- No indexar campos con alta cardinalidad (>100k valores únicos) sin agregación.
- Preferir campos normalizados sobre denormalizados.

### 7.2 Reglas de Embedding
- Si latencia <50ms: usar embeddings pre-computados.
- Si actualización frecuente: usar embedding en tiempo de query.
- multilingual solo si >20% de datos es multilingüe.

### 7.3 Reglas de Re-Indexado
- Re-indexado FULL ante cambio de modelo de embedding.
- Re-indexado INCREMENTAL ante cambios en campos fuente.
- Re-indexado MANUAL ante cambios de schema.

## 8. Casos de Uso Típicos

### 8.1 E-Commerce
- Entidades: producto, categoría, SKU.
- Enrichment: nombre + descripción + atributos como texto compuesto.
- Embedding: dim-384, modelo multilingual.
- Re-indexado: incremental por cambio de producto.

### 8.2 Sistema de Documentos
- Entidades: documento, versión, autor.
- Enrichment: contenido + metadata como documento Separado.
- Embedding: dim-1536, modelo de largo contexto.
- Re-indexado: batch diario.

### 8.3 Catálogo de Herramientas
- Entidades: tool, parámetro, configuración.
- Enrichment: nombre + firma + docstring.
- Embedding: dim-128, embedding básico.

## 9. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Schema parse error | DDL no estándar | Normalizar a SQL-92 antes de parsear |
| Embedding overflow | Texto > max_tokens | Truncar o chunkear |
| Cardinalidad extrema | Campo con millones de valores | Usar agregación o hash |
| Re-index loop | Dependencias circulares | Detectar ciclos en grafo de dependencias |

## 10. Criterios de Aceptación

### 10.1 Completitud
- [ ] Todas las entidades del schema tienen映射.
- [ ] Todos los campos fuente tienen estrategia.
- [ ] Política de re-indexado cubre todos los escenarios.

### 10.2 Trazabilidad
- [ ] Output incluye justificación técnica para cada decisión.
- [ ] Decisiones de embedding justificadas con benchmark si es posible.
- [ ] mapping documentado en formato legible para revisión.

## 11. Metadatos de Skill
- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: Parser de DDL, Catálogo de Embeddings
- **Tags**: database, semantic-search, RAG, embedding