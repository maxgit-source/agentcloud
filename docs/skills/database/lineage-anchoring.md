# Lineage Anchoring Skill - Gobierno de Linaje y Anclaje

## 1. Propósito
Asegurar trazabilidad absoluta: cada vector y cada respuesta híbrida incluye metadatos de origen (source, timestamp, version), permitiendo el anclaje inverso al registro factual en la base de datos madre para verificación, auditoría y prevención de alucinaciones.

## 2. Contexto
Esta skill es el sistema de gobierno que conecta búsquedas semánticas con datos transaccionales. Garantiza que ninguna respuesta generada por IA sea "flotando" sin anclaje a hechos verificables.

## 3. Responsabilidades Principales

### 3.1 Metadata de Linaje por Fuente
- **Para cada embedding**:
  - `source_table`: tabla origen del dato.
  - `source_id`: identificador del registro.
  - `source_version`: versión del registro en el momento del embedding.
  - `embedding_version`: versión del modelo de embedding.
  - `embedding_timestamp`: cuándo se generó el embedding.
  - `chunk_id`: identificador del chunk si aplica.
- **Para cada query result**:
  - `query_id`: identificador único de consulta.
  - `query_timestamp`: cuándo se ejecutó.
  - `intent classification`: cómo se clasificó.
  - `routing decision`: qué path(s) se usaron.

### 3.2 Anclaje Inverso (Reverse Anchoring)
- Dada una respuesta generada:
  1. Identificar entidades mentioned en la respuesta.
  2. Buscar en la tabla de linaje los registros correspondientes.
  3. Verificar que los facts claimados existan en la fuente.
  4. Generar reporte de anclaje: "verificado", "parcial", "no encontrado".
- Tipos de anclaje:
  - **Directo**: el hecho está en el registro fuente.
  - **Derivado**: inferido de múltiples registros.
  - **Interpolado**: inferido pero no explícito.

### 3.3 Trazabilidad de Transformaciones
- Registrar cadena de transformaciones:
```
Dato Original → Enrichment → Embedding → Query Result
```
- Cada paso incluye input hash y output hash.
- Facilitar auditoría completa del pipeline.

### 3.4 Prevención de Alucinaciones
- Detectar respuestas que no tienen anclaje.
- Score de confianza basado en:
  - Porcentaje de facts verificados.
  - Freshness de la fuente.
  - Consistencia entre múltiples fuentes.
- Flagging de respuestas de baja confianza:
  - Rojo: ningún fact verificado.
  - Amarillo: algunos facts verificados.
  - Verde: todos los facts verificados.

## 4. Entradas Esperadas
- `respuesta` (texto generado por el agente).
- `consulta_original` (query que originó la respuesta).
- `metadata_contexto` (resultado del hybrid router).
- `nivel_verificacion` (strict/relaxed).

## 5. Salidas Esperadas
- `anclaje_resultado`: facts verificados, no verificados, derivados.
- `confianza`: score 0-1 con breakdown.
- `reporte`: estructura del análisis de linaje.
- `alertas`: facts no encontrados o contradictorios.

## 6. Flujo Operativo

```
1. Extraer entidades y claims de la respuesta
2. Consultar tabla de linaje por cada entidad
3. Para cada claim, verificar en fuente original
4. Calcular score de confianza agregado
5. Generar reporte de anclaje
6. Si nivel strict y confianza < threshold → rechazar/advierter
7. Adjuntar metadata al resultado final
```

## 7. Reglas de Comportamiento

### 7.1 Reglas de Metadata
- Toda respuesta debe tener linaje accesible.
- El timestamp de origen debe ser consultable.
- Version de embedding debe coincidir para comparar.

### 7.2 Reglas de Anclaje
- Si claim ссылается a dato específico → verificar existencia.
- Si claim es agregación → verificar que datos fuente existen.
- Si claim contradice fuente → marcar como conflicto.

### 7.3 Reglas de Confianza
- Confianza = (facts_verificados / total_claims) × freshness_factor.
- Threshold strict: >0.8 para aprobar.
- Threshold relaxed: >0.5 para aprobar.

## 8. Casos de Uso Típicos

### 8.1 Verificación de Respuesta RAG
- Usuario pregunta: "¿Qué productos ofrece Tesla?"
- Sistema recupera documentos.
- Lineage Anchoring verifica que productos mentionados existen en DB.
- Reporte: "3/3 facts verificados, confianza 1.0"

### 8.2 Auditoría de Decisiones
- Análisis de por qué se recomendó X.
- Trazabilidad completa desde query hasta recommendation.
- Identificar sesgos en datos fuente.

### 8.3 Debug de Alucinaciones
- Detectar fuente de información incorrecta.
- Traceback completo del pipeline.
- Identificar paso donde ocurrió el error.

## 9. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Linaje no encontrado | Datos re-indexed sin actualizar metadata | Reconstruir índice de linaje |
| Contradicción | Datos cambiaron entre embedding y query | Usar version checking |
| Claim ambiguo | No se puede parsear la claim | Devolver "no verificable" con razón |

## 10. Criterios de Aceptación

### 10.1 Trazabilidad
- [ ] Cada resultado tiene metadata de origen.
- [ ] Anclaje inverso es consultable post-hoc.
- [ ] Cadena de transformaciones preservada.

### 10.2 Prevención de Alucinaciones
- [ ] Score de confianza calculado.
- [ ] Threshold configurable enforced.
- [ ] Reporte de facts verificados adjunto.

### 10.3 Auditoría
- [ ] Query history con linaje accesible.
- [ ] Capacidad de replay de decisiones.
- [ ] Export de auditoría completo.

## 11. Metadatos de Skill
- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: Metadata Store, Semantic Store, SQL Store
- **Tags**: lineage, anchoring, trust, audit, hallucination-prevention