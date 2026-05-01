# Evolutionary Architecture Skill

## 1. Propósito
Diseñar arquitecturas evolutivas: estilos, patrones de resiliencia, acoplamiento/cohesión, y estrategias de versionado.

## 2. Contexto
La arquitectura debe cambiar con el tiempo. Diseñar para evolución, no para perfección inicial.

## 3. Responsabilidades Principales

### 3.1 Estilos Arquitectónicos

| Estilo | Cuándo Usar | Pros | Contras |
|--------|-------------|------|---------|
| Monolito modular | Startup, <20 devs | Simple, deploy simple | Acoplamiento |
| Microservicios | >50 devs, múltiplesteams | Escalabilidad | Distribución |
| Service-based | Mediano | Datos centralizados | coupling |
| Hexagonal | Alta testability | Ports/adapters | Verbosity |
| CQRS | Read/write mismatch | Optimización read | Complejidad |
| Event sourcing | Audit trail | Reconstrucción | Complejidad |
| Actors | Alta concurrencia | Model natural | Learning curve |
| Pipe & filter | Data pipelines | Reusability | Latencia |
| Space-based | Alta escalabilidad | Partition tolerance | Complexity |

### 3.2 Patrones de Resiliencia

#### Circuit Breaker
```
Closed -> Open -> Half-Open
Failures threshold -> Open
Timeout -> Half-Open
Success -> Closed
```

#### Bulkhead
- Aislamiento de recursos.
- Pools separados.
- Fallback isolate.

#### Retry con Backoff
```go
for i := 0; i < 3; i++ {
    err := call()
    if err == nil {
        return nil
    }
    time.Sleep(time.Duration(1<<i) * time.Second)
}
```

#### Timeouts
- Timeout por operación.
- Deadline propagation.
- Circuit breaker integration.

#### Colas de Espera
- Producer: publish.
- Consumer: ack.
- Dead letter queue.

#### Idempotencia
```go
func Process(req Request) error {
    // Check if already processed
    if exists(req.ID) {
        return nil  // Idempotent
    }
    // Process
    store(req.ID)
    return nil
}
```

### 3.3 Acoplamiento y Cohesión

#### Ley de Demeter
- Solo hablar con amigos inmediatos.
- No cadenas de llamadas: `a.b.c.d()`.

#### Principios SOLID
- **S**: Single responsibility.
- **O**: Open/closed.
- **L**: Liskov substitution.
- **I**: Interface segregation.
- **D**: Dependency inversion.

#### Principios de Empaquetado
- **REP**: Release equivalence principle.
- **CCP**: Common reuse principle.
- **CRP**: Common closure principle.

#### Métricas
- **I**: Instabilidad = Ce/Ca.
- **A**: Abstracción.

### 3.4 Diseño para Degradación

#### Graceful Degradation
- Feature flagging.
- Fallback responses.
- Circuit breakers.

#### Fail-Safe
- Default behaviors cuando servicio caído.

### 3.5 Versionado y Compatibilidad

#### Postel's Law
- Ser liberal en lo que aceptas.
- Ser conservador en lo que envías.

#### API Versioning
- URI: `/v1/`, `/v2/`.
- Header: `Accept: application/vnd.api.v2+json`.
- Query: `?version=2`.

#### Schema Evolution
- **Compatible forward**: new field, old code ignores.
- **Compatible backward**: old field, new code ignores.
- **Breaking**: remove field, change type.

## 4. Entradas
- `size_team`: tamaño del equipo.
- `constraints`: latency, budget.
- `evolution_needs`: qué cambiará.

## 5. Salidas
- `architecture`: estilo seleccionado.
- `patterns`: resiliencia a implementar.
- `versioning`: estrategia de versionado.

## 6. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Premature optimization | Over-engineering | YAGNI |
| Tight coupling | Shared database | Boundaries claras |

## 7. Criterios de Aceptación
- [ ] Estilo justificado por contexto.
- [ ] Patrones de resiliencia implementados.
- [ ] Estrategia de versionado definida.