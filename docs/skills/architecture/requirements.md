# Requirements Analysis and Formal Specification Skill

## 1. Propósito
Analizar requisitos de stakeholders, definir atributos de calidad con métricas objetivas, y modelar formalmente procesos y estados.

## 2. Contexto
Fundamento para cualquier esfuerzo de arquitectura. Sin requisitos claros, cualquier solución es correcta.

## 3. Responsabilidades Principales

### 3.1 Análisis de Stakeholders
- **Identificar stakeholders**: users, business, development, operations.
- **Capturar needs**: entrevistas, workshops, surveys.
- **Resolver conflictos**: priorización, trade-offs documentados.

### 3.2 Atributos de Calidad
| Atributo | Métrica | Target |
|----------|--------|--------|
| Disponibilidad | Uptime | 99.9% (4h downtime/año) |
| Latencia | p99 | <200ms |
| Throughput | RPS | >10k |
| Consistencia | Model | Eventual/Strong |
| Durabilidad | RPO | <5 min |
| Mantenibilidad | MTTR | <1 hora |

### 3.3 Modelado Formal

#### Máquinas de Estado Finitos
```
States: Idle, Processing, Completed, Failed
Events: Start, Success, Error, Retry
Initial: Idle
Final: Completed | Failed

Idle --Start--> Processing
Processing --Success--> Completed
Processing --Error--> Failed
Failed --Retry--> Processing
```

#### Statecharts (Harel)
- Jerarquía de estados.
- Orthogonal regions (paralelismo).
- Guard conditions.
- Actions entry/exit.

#### TLA+
```tla
VARIABLE state, data

Init == state = "idle"

Next ==
    \/ state = "idle" /\ data' = {}
    \/ state = "processing" /\ data' = data \cup {response}
```

#### Alloy
```alloy
sig Request {}
pred process[r: Request] {
    r.status = "processing"
    r.status' = "completed"
}
```

### 3.4 Invariantes y Contratos
- **Invariante de sistema**: condición siempre verdadera.
- **Precondición**: debe cumplirse antes.
- **Postcondición**: debe cumplirse después.
- **Contrato entre servicios**: agreed interface + behavior.

## 4. Entradas
- `stakeholders`: lista de interesados.
- `needs_bruts`: raw requirements.
- `constraints`: deadlines, budget.

## 5. Salidas
- `atrributes`: качества con métricas.
- `models`: FSM/Statechart/TLA+.
- `contracts`: service contracts.

## 6. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Requisitos vagos | Ambiguous language | Ejemplificar, metricar |
| Missing quality | Solo functional specs | Agregar atributos |
| Conflicto sin resolver | Stakeholder disagreement | Facilitar negociación |

## 7. Criterios de Aceptación
- [ ] Atributos de calidad con métricas.
- [ ] Modelo formal verificable.
- [ ] Contratos claros.