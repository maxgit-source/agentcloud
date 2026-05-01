# Design Decision Analytics Skill

## 1. Propósito
Dominar análisis de decisiones: trade-off analysis, risk analysis, capacity planning, y post-mortems.

## 2. Contexto
Las decisiones de arquitectura tienen consecuencias. documentarlas y analizar su impacto sistemáticamente.

## 3. Responsabilidades Principales

### 3.1 Trade-Off Analysis

#### Matriz de Decisión Ponderada
```
| Criterio | Peso | Opción A | Opción B | Opción C |
|----------|------|----------|----------|----------|
| Latencia | 0.3 | 9 | 7 | 8 |
| Costo    | 0.3 | 6 | 9 | 7 |
| Complej.| 0.2 | 7 | 5 | 8 |
| Scaling  | 0.2 | 8 | 6 | 9 |

Score = Σ(peso × rating)
```

#### Análisis de Sensibilidad
- Cómo cambia el resultado si weights cambian.
- Identificar criterios críticos.
- Escenarios: best/worst/expected.

### 3.2 Risk y Threat Analysis

#### STRIDE
| Category | Ejemplo |
|----------|--------|
| Spoofing | Impersonation |
| Tampering | Data modification |
| Repudiation | No audit |
| Information disclosure | Data leak |
| Denial of service | Service down |
| Elevation of privilege | Privilege escalation |

### 3.3 Capacity Planning

#### Back-of-the-Envelope
```
- Users: 1M
- Requests/user/day: 10
- QPS: 1M × 10 / 86400 ≈ 115
- With 10x burst: ~1150 QPS
- Per server: 100 QPS → need 12 servers
- Add 2x for safety: 24 servers
```

#### Cálculo de Recursos
- CPU: request/second × CPU_per_request.
- Memory: concurrent_users × memory_per_user.
- Network: bandwidth × users.

### 3.4 Root Cause Analysis

#### 5 Whys
```
1. Why did service fail? → Database connection exhausted
2. Why exhausted? → Connection pool too small
3. Why too small? → Misconfigured
4. Why misconfigured? → No validation on config
5. Why no validation? → No code review on config changes
→ SOLUTION: Add config validation
```

#### Ishikawa ( fishbone)
```
Effect
├── Method
│   └── Missing unit test
├── Machine
│   └── Resource exhausted
├── Material
│   └── Outdated dependency
├── Measurement
│   └── No monitoring
├── Mother Nature
│   └── DDOS attack
└── Man
    └── Missing training
```

#### Post-Mortems Blameless
- What happened.
- Impact.
- Root cause.
- Action items.
- Timeline.

## 4. Entradas
- `options`: alternativas a evaluar.
- `criteria`: criterios de decisión.
- `constraints`: limitaciones.

## 5. Salidas
- `decision`: opción recomendada.
- `justification`: rationale.
- `risks`: risks identificados.
- `action_items`: tareas.

## 6. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Decision paralysis | Too many options | Simplificar con constraints |
| Confirmation bias | Solo confirmar hipótesis | Alternativas múltiples |

## 7. Criterios de Aceptación
- [ ] Decisión justificada con datos.
- [ ] Riesgos identificados.
- [ ] Action items cuantificables.