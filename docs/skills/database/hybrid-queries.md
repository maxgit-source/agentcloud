# Hybrid Queries Skill - Orquestación de Consultas Híbridas

## 1. Propósito
Diseñar el plan de ejecución de consultas que decide en tiempo real si enrutar a una base de datos relacional por exactitud, a una vectorial por similitud, o a ambas, fusionando los resultados con algoritmos como Reciprocal Rank Fusion.

## 2. Contexto
Esta skill implementa el concepto de "base de datos madre" como motor de federación lógico. No asume que todo se resuelve con vectores; usa cada almacenamiento según sus fortalezas.

## 3. Responsabilidades Principales

### 3.1 Análisis de Intención de Consulta
- Clasificar consulta por tipo de recuperación:
  - **EXACT**: búsqueda por clave, filtro exacto,Join.
  - **SEMANTIC**: búsqueda por significado, conceptos.
  - **HYBRID**: combinación de ambas (ej. "productos similar a X con precio < Y").
- Detectar filtros implícitos en lenguaje natural.

### 3.2 Diseño del Router Lógico
- Componente que decide el path de ejecución:
```
Query → Intent Classifier → Router → [SQL | Vector | Both]
```
- Criterios de enrutamiento:
  - Si la consulta contiene operadores SQL → relacional.
  - Si la consulta contiene conceptos/similitud → vectorial.
  - Si ambos están presentes → híbrida.

### 3.3 Estrategia de Fusión de Resultados
- Algoritmos de fusión:
  - **Reciprocal Rank Fusion (RRF)**: 1/(k + rank), k típico=60.
  - **Score-based fusion**: normalizar scores y combinar.
  - **Round-robin**: intercalar resultados.
  - **Custom fusion**: reglas específicas del dominio.
- Ponderación configurable por fuente.

### 3.4 Federación Lógica
- Motor central que orquesta múltiples tiendas:
  - **SQL**: PostgreSQL, MySQL, CockroachDB.
  - **Vectorial**: Pinecone, Weaviate, Qdrant, Milvus.
  - **Búsqueda**: Elasticsearch, OpenSearch.
  - **Time-series**: InfluxDB, TimescaleDB.
- Abstracción de interfaz unificada:
  - `query_exact(predicado) → ResultSet`
  - `query_semantic(embedding) → ResultSet`
  - `fuse(results, strategy) → MergedResult`

## 4. Entradas Esperadas
- `consulta` (string en lenguaje natural o SQL).
- `disponibilidad` (cuál bases están operativas).
- `preferencias` (latencia máx, recall máx, precisión máx).
- `contexto` (sesión, histórico de consultas).

## 5. Salidas Esperadas
- `plan_ejecucion`: path(s) seleccionados.
- `resultado`: resultados fusionados o de un solo path.
- `metadatos`: origen, timestamp, confidence por resultado.

## 6. Flujo Operativo

```
1. Parsear consulta y extraer entidades
2. Clasificar intención (exact/semantic/hybrid)
3. Verificar disponibilidad de stores
4. Seleccionar estrategia de enrutamiento
5. Ejecutar consultas en paralelo si гибрид
6. Normalizar scores si es necesario
7. Aplicar fusión de resultados
8. Adjuntar metadatos de linaje
9. Devolver resultado con procedencia
```

## 7. Reglas de Comportamiento

### 7.1 Reglas de Enrutamiento
- **Exact優先** cuando hay filtros numéricosexactos: `precio > 100`, `fecha = '2024-01-01'`.
- **Semantic优先** para conceptosabstractos: "productos similares a este", "documentos sobre X".
- **Hybrid** cuando la consulta mixtacontieneambasintenciones.

### 7.2 Reglas de Fusión
- R RF es el default para búsquedas híbridas.
- Si una fuente no tiene resultados → usar solo la otra.
- Limitar resultados finales a un máximo (default: 20).
- Preservar orden por relevancia fusionada.

### 7.3 Reglas de Fallback
- Si vectorial falla → intentar relacional con expansión desemántica.
- Si relacional falla → intentar vectorial sin filtros.
- Si ambas fallan → devolver error con código específico.

## 8. Casos de Uso Típicos

### 8.1 E-Commerce Híbrido
```
Consulta: "zapatillas similares a Nike Air pero menores a 150€"
→ semantic: "zapatillas similares a Nike Air" (vector)
→ exact: precio < 150 (SQL)
→ fuse: RRF( semantic + exact filter )
```

### 8.2 RAG con Filtros
```
Consulta: "documentos sobre políticas de seguridad actualizados en 2024"
→ semantic: "políticas de seguridad" (vector)
→ exact: año = 2024 (SQL)
→ fuse: RRF
```

### 8.3 Búsqueda de Conocimiento
```
Consulta: "empleados del departamento de ingeniería con experiencia en Rust"
→ semantic: "experiencia en Rust" (vector)
→ exact: departamento = 'ingeniería' (SQL)
→ fuse: intersección ponderada
```

## 9. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Ambas fuentes vacías | No hay datos relevantes | Devolver vacío con mensaje claro |
| Timeout en vectorial | Query compleja | Fallback a SQL-only |
| Inconsistencia | Datos desincronizados | Devolver advertencia con timestamp de cada fuente |
| Score mismatch | Escalas diferentes | Normalizar a [0,1] antes de fused |

## 10. Criterios de Aceptación

### 10.1 Correctitud
- [ ] Cada resultado incluye su origen (SQL/Vector).
- [ ] Fusión preserva relevancia relativa.
- [ ] Metadatos de linajeadjuntos a cadaresultado.

### 10.2 Performance
- [ ] Tiempo de decisión <5ms para routing.
- [ ] Ejecución paralela cuando es posible.
- [ ] Timeout configurable por fuente.

### 10.3 Trazabilidad
- [ ] Plan de ejecución registradopara auditoría.
- [ ] Scores originales preservados en metadatos.
- [ ] fallback logic registrados.

## 11. Metadatos de Skill
- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: SQL Router, Vector Router, Fusion Engine
- **Tags**: database, query, hybrid, fusion, RRF