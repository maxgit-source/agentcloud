# Operationalization Skill - Operacionalización Avanzada

## 1. Propósito
Implementar plan de mantenimiento predictivo: monitoreo de deriva semántica, estrategias de re-indexado incremental para índices HNSW, y diseño de pipelines de Change Data Capture (CDC) para garantizar frescura y coherencia de los datos.

## 2. Contexto
Esta skill asegura que el sistema de búsqueda semántica se mantenga operativo y preciso en producción, con procesos automatizados de mantenimiento y detección temprana de problemas.

## 3. Responsabilidades Principales

### 3.1 Monitoreo de Deriva Semántica
- **Detección de drift**:
  - Embedding drift: cambio en distribución de vectores.
  - Query drift: cambio en patrones de consulta.
  - Result drift: cambio en resultados devueltos.
- **Métricas a monitorear**:
  - Centroide del índice vs. histórico.
  - Queries más frecuentes vs. anteriores.
  - Tasa de resultados vacíos.
  - Latencia de query.

### 3.2 Estrategias de Re-Indexado Incremental
- **HNSW Index Management**:
  - HNSW permite inserción incremental (no full rebuild).
  - Configurar EfParameter (search width) y M (connections per layer).
  - Re-indexado incremental por batches.
  - Full re-index solo cuando drift > threshold.
- **Política de re-indexado**:
  - **Tiempo real**: insertar cada N registros.
  - **Programado**: cada N horas/días.
  - **Por evento**: triggered por cambio en fuente.
- **Handling de deletes**:
  - Soft deletes (marcar como inactivo).
  - Re-index completo para purgar.

### 3.3 Pipeline de Change Data Capture (CDC)
- **Arquitectura CDC**:
```
Fuente → CDC Connector → Message Queue → Transformer → Vector Store
```
- **Conectores CDC**:
  - Debezium (PostgreSQL, MySQL, MongoDB).
  - AWS DMS.
  - Oracle GoldenGate.
  - Custom binlog reader.
- **Transformaciones**:
  - Enrichment de dato cambios.
  - Generación de embedding.
  - Mapping a schema de índice vectorial.
- **Garantías**:
  - Exactly-once delivery (idempotency keys).
  - Orden causal preservado.
  - Handling de schema changes.

### 3.4 Diseño de Alarmas y SLOs
- **SLOs a definir**:
  - Freshness: tiempo entre cambio fuente y searchable < X minutos.
  - Recall: relevante resultados en top-k > Y%.
  - Latencia: p99 query time < Z ms.
- **Alarmas**:
  - Index size anomaly.
  - Latencia spike.
  - CDC lag creciente.
  - Error rate elevado.

## 4. Entradas Esperadas
- `config` (topología de CDC, schedules).
- `thresholds` (drift detection, SLOs).
- `alarma_config` (channels, severidades).

## 5. Salidas Esperadas
- `cdc_pipeline`: specs del pipeline completo.
- `reindex_policy`: estrategia y schedule.
- `alarmas`: configuración de monitoring.
- `dashboards`: métricas a visualizar.

## 6. Flujo Operativo

```
1. Diseñar arquitectura CDC según fuente
2. Configurar conectores y cola de mensajes
3. Definir transformer para enrichment
4. Establecer política de re-indexado
5. Configurar métricas y umbrales de drift
6. Diseñaralarmas y SLOs
7. Generar configuración de monitoring
```

## 7. Reglas de Comportamiento

### 7.1 Reglas de CDC
- CDC debe tolerar fallos de downstream (retry con backoff).
- Schema changes requieren reprocesamiento de mensajes affected.
- Ordene preserved para mantenimiento de consistencia.

### 7.2 Reglas de Re-Indexado
- Incremental para cambios <10% del índice.
- Full re-index para cambios >50%.
- Re-index durante off-peak hours.

### 7.3 Reglas de Monitoreo
- Metricar: CDC lag, query latency, index health.
- Alertar si lag > X minutos por más de Y minutos.
- Dashboard con vistas operativo, calidad, y capacidad.

## 8. Casos de Uso Típicos

### 8.1 E-Commerce en Tiempo Real
- CDC de PostgreSQL a Pinecone/Weaviate.
- Re-indexado incremental cada 5 minutos.
- Alarmas: lag > 10 min = crítico.
- Dashboard: productos actualizados, búsqueda revenue.

### 8.2 Document Management
- CDC de MongoDB a Elasticsearch + vector store.
- Batch de enrichment diario.
- Re-indexado semanal completo.
- SLO: freshness < 1 hora.

### 8.3 Knowledge Base Corporativo
- CDC de múltiplessistemas.
- Enrichment enriquecido con LLM.
- Re-indexado por evento.
- SLO: recall > 0.85.

## 9. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| CDC lag infinito | Consumer caído | Restart con last offset known |
| Schema mismatch | Fuente cambió schema | Reconstruir transformer |
| Embedding drift | Modelo entrenadocon datos outdated | Re-entrenar o re-indexar |
| Index corruption | Crash durante write | Restore from backup + re-index |

## 10. Criterios de Aceptación

### 10.1 Automatización
- [ ] CDC corre sin intervención manual.
- [ ] Re-indexado programado y ejecutado.
- [ ] Alarmas con acciones automáticas.

### 10.2 Observabilidad
- [ ] Métricas de CDC lag visibles.
- [ ] Dashboard de salud del índice.
- [ ] Log de re-indexados con resultados.

### 10.3 Confiabilidad
- [ ] SLOs monitoreados y publicados.
- [ ] Recovery procedure documentado.
- [ ] Testing de failover documentado.

## 11. Metadatos de Skill
- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: CDC Connector, Vector Store, Monitoring
- **Tags**: CDC, operationalization, monitoring, maintenance