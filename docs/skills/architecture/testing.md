# Testing, Verification and Operations Skill

## 1. Propósito
Dominar estrategias de testing exhaustivas: mutation, property-based, fuzzing, chaos, y estrategias operacionales.

## 2. Contexto
Testing no es optional. La calidad del código es proporcional a la calidad de las pruebas.

## 3. Responsabilidades Principales

### 3.1 Estrategias de Pruebas Exhaustivas

#### Mutation Testing
- Mutantes: cambiar código ligeramente.
- Si tests pasan → mutante no detectado → weak test.
- Coverage de mutantes.
- Pitest (Java), Mutmut (Python).

#### Property-Based Testing
```haskell
prop_sort :: [Int] -> Bool
prop_sort xs = sorted (sort xs) && length (sort xs) == length xs
```
- Hypothesis (Python).
- QuickCheck (Haskell).
- Proptest (Rust).

#### Fuzzing
| Tool | Target |
|------|--------|
| libFuzzer | C/C++ |
| AFL++ | Any |
| OSS-Fuzz | Open source |
| Jazelle | JVM |

```c
// Fuzz target
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    parse(data, size);
    return 0;
}
```

### 3.2 Chaos Engineering

#### Principios
- Establecer steady state.
- Hypothesis: system continuará behave.
- Inject real failure.
- Observe deviation.

#### Herramientas
- **Chaos Monkey**: random termination.
- **Litmus**: Kubernetes.
- **Gremlin**: multi-provider.

### 3.3 Pruebas de Carga/Stress

#### Tipos de Prueba
| Tipo | Propósito |
|------|----------|
| Load | Steady state performance |
| Stress | Beyond breaking point |
| Soak | Extended duration |
| Spike | Sudden burst |
| Surge | Capacity planning |

#### Herramientas
- **k6**: scriptable load testing.
- **Locust**: Python-based.
- **Gatling**: Scala DSL.
- **wrk**: HTTP benchmarking.

### 3.4 Simulacros de Dependencias

#### Toxiproxy
```bash
# Iniciar proxy
toxiproxy-cli listen localhost:8667
# Crear downstream
toxiproxy-cli upstream create mysql:8666 -h localhost:8667
# Agregar latency
toxiproxy-cli pc mysql:8666 -d latency -a "latency=1000"
```

### 3.5 Observabilidad

#### Distributed Tracing
```python
from opentelemetry import trace
tracer = trace.get_tracer(__name__)

with tracer.start_as_current_span("request") as span:
    span.set_attribute("http.url", url)
    # do work
```

#### Métricas Dimensionales
- Cardinalidad: high vs low.
- Aggregation: sum, avg, p50, p95, p99.
- Recording rules.

#### LogsEstructurados
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "level": "INFO",
  "message": "Request processed",
  "request_id": "abc123",
  "latency_ms": 150
}
```

### 3.6 CI/CD

#### Deployment Strategies
| Strategy | Description | Rollback |
|----------|-------------|----------|
| Blue-Green | Two identical environments | Instant |
| Canary | Small % first | Manual |
| Rolling | One by one | Auto |
| Feature Flags | Toggle in runtime | Instant |

#### Verify and Rollback
- Health check after deploy.
- Metrics monitoring.
- Auto-rollback on error rate spike.

### 3.7 IaC y GitOps

#### Terraform
```hcl
resource "aws_instance" "web" {
  ami = "ami-xxx"
  instance_type = "t2.micro"
}
```

#### GitOps
- Git como source of truth.
- ArgoCD, Flux.
- Drift detection.

## 4. Entradas
- `test_strategy`: tipos de prueba.
- `environment`: target.
- `slo`: objetivos.

## 5. Salidas
- `test_plan`: estrategia de prueba.
- `chaos_experiments`: experimentos de chaos.
- `ci_cd_config`: pipeline.

## 6. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Flaky tests | Timing dependencies | Fix timing, skip if needed |
| Test coverage illusion | Tests weak | Mutation testing |

## 7. Criterios de Aceptación
- [ ] Estrategia de testing completa.
- [ ] Experimentos de chaos documentados.
- [ ] Pipeline de deployment con rollback.