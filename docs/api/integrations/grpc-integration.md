# Integración gRPC - Especificación Extensa

## 1. Introducción a gRPC

### 1.1 Propósito

Este documento establece la especificación completa de la capa de comunicación gRPC entre el REST Gateway (Java) y el servidor del agente (Python). La integración gRPC es el puente interno que permite que los requests HTTP de clientes se traduzcan en operaciones procesadas por el agente de IA.

### 1.2 Arquitectura de Comunicación

```
┌─────────────────────────────────────────────────────────────────┐
│                    REST GATEWAY (Java)                         │
│  ┌───────────────────────────────────────────────────────┐       │
│  │                  AgentService                        │       │
│  │  • Übersetzt REST → gRPC                              │       │
│  │  • Retry logic                                      │       │
│  │  • Circuit breaker                                │       │
│  └───────────────────────────────────────────────┘       │
│                          │                              │
│                          ▼                              │
│  ┌───────────────────────────────────────────────────────┐       │
│  │            gRPC Client (Stub)                      │       │
│  │  • Channel management                              │       │
│  │  • Load balancing                              │       │
│  │  • Deadlines                                 │       │
│  └───────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────┬─────────────────────┘
                                                  │
                                    gRPC/Protocol Buffers
                                                  │
                                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                 gRPC SERVER (Python)                             │
│  ┌───────────────────────────────────────────────────────┐       │
│  │                  Handlers                              │       │
│  │  • Chat handler                                       │       │
│  │  • Text handler                                      │       │
│  │  • Image handler                                     │       │
│  │  • Task handler                                     │       │
│  │  • Health handler                                   │       │
│  └───────────────────────────────────────────────┘       │
│                          │                              │
│                          ▼                              │
│  ┌───────────────────────────────────────────────────────┐       │
│  │               Business Logic (Agente)              │       │
│  └───────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Definición de Servicios

### 2.1 Archivo Proto

**Ubicación**: `shared/proto/agent.proto`

```protobuf
syntax = "proto3";

package agentcloud.gemini.v1;

option java_multiple_files = true;
option java_package = "com.agentcloud.grpc";
option java_outer_classname = "AgentProto";

service GeminiAgentService {
  rpc Chat(ChatRequest) returns (ChatResponse);
  rpc ProcessText(TextRequest) returns (TextResponse);
  rpc AnalyzeImage(ImageRequest) returns (ImageResponse);
  rpc ExecuteTask(TaskRequest) returns (TaskResponse);
  rpc HealthCheck(HealthCheckRequest) returns (HealthCheckResponse);
}

// Messages
message ChatRequest {
  string prompt = 1;
  string session_id = 2;
  string conversation_id = 3;
  map<string, string> metadata = 4;
}

message ChatResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
  map<string, string> metadata = 4;
}

message TextRequest {
  string prompt = 1;
  string operation = 2;
  map<string, string> parameters = 3;
}

message TextResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
  map<string, string> metadata = 4;
}

message ImageRequest {
  string image_url = 1;
  string image_path = 2;
  string prompt = 3;
}

message ImageResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
  map<string, string> metadata = 4;
}

message TaskRequest {
  string task = 1;
  map<string, string> context = 2;
}

message TaskResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
  map<string, string> metadata = 4;
}

message HealthCheckRequest {}

message HealthCheckResponse {
  string status = 1;
  string version = 2;
  map<string, string> services = 3;
}
```

### 2.2 Nomenclatura de Servicios

| Servicio | Interfaz | Puerto Default |
|----------|----------|--------------|
| GeminiAgentService |Unary | 50051 |

---

## 3. Client Configuration

### 3.1 Java gRPC Client

**Configuración del Channel**:

```java
@Bean
public ManagedChannel grpcChannel() {
    return NettyChannelBuilder
        .forAddress(host, port)
        .usePlaintext()  // Solo para desarrollo
        // .useTransportSecurity()  // Para producción
        .maxInboundMessageSize(100 * 1024 * 1024)  // 100MB
        .keepAliveTime(30, TimeUnit.SECONDS)
        .keepAliveTimeout(10, TimeUnit.SECONDS)
        .build();
}
```

**Configuración del Stub**:

```java
@Bean
public GeminiAgentServiceBlockingStub agentServiceStub(ManagedChannel channel) {
    return GeminiAgentServiceGrpc.newBlockingStub(channel)
        .withDeadlineAfter(30, TimeUnit.SECONDS);
}
```

### 3.2 Opciones de Channel

| Opción | Valor | Descripción |
|--------|------|------------|
| `maxInboundMessageSize` | 100MB | Máximo mensaje entrante |
| `maxOutboundMessageSize` | 100MB | Máximo mensaje saliente |
| `keepAliveTime` | 30s | keep-alive间隔 |
| `idleTimeout` | 4h | Timeout de inactividad |
| `connectionTimeout` | 10s | Timeout de conexión |

### 3.3 Retry Configuration

```java
@Bean
public RetryPolicy retryPolicy() {
    return RetryPolicy.newBuilder()
        .setMaxRetries(3)
        .setInitialBackoff(Duration.ofMillis(500))
        .setMaxBackoff(Duration.ofSeconds(10))
        .setBackoffMultiplier(2.0)
        .setPerRequestTimeout(Duration.ofSeconds(30))
        .addHeader("retryable-status-code", Code.UNAVAILABLE.name())
        .addHeader("retryable-status-code", Code.DEADLINE_EXCEEDED.name())
        .build();
}
```

---

## 4. Error Handling

### 4.1 Mapeo de Códigos gRPC a HTTP

| Código gRPC | Código HTTP | Error Response |
|------------|------------|---------------|
| OK | 200 | `{ success: true }` |
| INVALID_ARGUMENT | 400 | AGENT_VALIDATION_ERROR |
| NOT_FOUND | 404 | AGENT_NOT_FOUND |
| UNAUTHENTICATED | 401 | AGENT_UNAUTHORIZED |
| PERMISSION_DENIED | 403 | AGENT_FORBIDDEN |
| RESOURCE_EXHAUSTED | 429 | AGENT_RATE_LIMITED |
| INTERNAL | 500 | AGENT_INTERNAL_ERROR |
| UNAVAILABLE | 503 | AGENT_UNAVAILABLE |
| DEADLINE_EXCEEDED | 504 | AGENT_UPSTREAM_TIMEOUT |

### 4.2 Manejo de Errores en Java

```java
public AgentResponse handleGrpcError(StatusRuntimeException e) {
    Status.Code code = e.getStatusCode();
    
    switch (code) {
        case INVALID_ARGUMENT:
            return AgentResponse.error(
                "AGENT_VALIDATION_ERROR",
                e.getMessage()
            ).withHttpStatus(400);
            
        case UNAVAILABLE:
            return AgentResponse.error(
                "AGENT_UPSTREAM_UNAVAILABLE",
                "El servicio no está disponible"
            ).withHttpStatus(502);
            
        case DEADLINE_EXCEEDED:
            return AgentResponse.error(
                "AGENT_UPSTREAM_TIMEOUT",
                "Timeout esperando respuesta"
            ).withHttpStatus(504);
            
        default:
            return AgentResponse.error(
                "AGENT_INTERNAL_ERROR",
                "Error interno"
            ).withHttpStatus(500);
    }
}
```

---

## 5. Timeouts y Deadlines

### 5.1 Timeouts por Método

| Método | Timeout Default | Timeout Máximo |
|--------|---------------|----------------|
| Chat | 30s | 60s |
| ProcessText | 30s | 60s |
| AnalyzeImage | 60s | 120s |
| ExecuteTask | 60s | 120s |
| HealthCheck | 5s | 10s |

### 5.2 Configuración de Timeouts

```java
@Bean
public GeminiAgentServiceBlockingStub agentServiceStub(
        ManagedChannel channel,
        @Value("${grpc.timeout.default:30}") int defaultTimeout,
        @Value("${grpc.timeout.max:60}") int maxTimeout
) {
    return GeminiAgentServiceGrpc.newBlockingStub(channel)
        .withDeadlineAfter(defaultTimeout, TimeUnit.SECONDS);
}
```

### 5.3 Deadline Propagation

```
HTTP Request → Java Gateway → gRPC deadline → Python handler → Gemini API
```

El deadline se propaga desde el request HTTP original al servidor Python y se verifica en cada paso.

---

## 6. Health Checks

### 6.1 gRPC Health Protocol

```protobuf
package grpc.health.v1;

service Health {
  rpc Check(HealthCheckRequest) returns (HealthCheckResponse);
  rpc Watch(HealthCheckRequest) returns (stream HealthCheckResponse);
}

message HealthCheckRequest {}

message HealthCheckResponse {
  enum ServingStatus {
    UNKNOWN = 0;
    SERVING = 1;
    NOT_SERVING = 2;
    SERVICE_UNKNOWN = 3;
  }
  ServingStatus status = 1;
}
```

### 6.2 Implementación

```python
class HealthServicer(healthServicer_pb2Servicer):
    
    def Check(self, request, context):
        return health_pb2.HealthCheckResponse(
            status=health_pb2.HealthCheckResponse.SERVING
        )
```

### 6.3 Health Check desde Gateway

```java
public void checkGrpcHealth() {
    HealthCheckResponse response = healthStub.check(
        HealthCheckRequest.getDefaultInstance()
    );
    
    if (response.getStatus() != ServingStatus.SERVING) {
        throw new ServiceUnavailableException("gRPC health check failed");
    }
}
```

---

## 7. Conexión y Reconnection

### 7.1 Connection Pool

```java
@Bean
public ManagedChannel grpcChannel(
        @Value("${grpc.host:localhost}") String host,
        @Value("${grpc.port:50051}") int port
) {
    return ManagedChannelBuilder
        .forAddress(host, port)
        .usePlaintext()
        .enableRetry()
        .maxRetryAttempts(3)
        .build();
}
```

### 7.2 Reconnection Strategy

| Estado | Acción |
|--------|--------|
| CONNECTED | Usar normalmente |
| IDLE | Reconectar cuando se necesite |
| CONNECTING | Esperar, no bloquear |
| TRANSIENT_FAILURE | Retry con backoff |
| SHUTDOWN | No reconectar |

### 7.3 Connection Health

```
Ping cada 30 segundos
Si 3 pings fallan → channel unhealthy
Channel unhealthy → crear nuevo channel
```

---

## 8. Load Balancing

### 8.1 Client-side Load Balancing

```java
@Bean
public LoadBalancerRegistry loadBalancerRegistry() {
    LoadBalancerRegistry registry = LoadBalancerRegistry.getDefaultRegistry();
    registry.register(new RoundRobinLoadBalancerFactory());
    return registry;
}
```

### 8.2 Estrategias

| Estrategia | Uso | Descripción |
|------------|-----|-------------|
| round_robin | Default | Distribuir evenly |
| pick_first | Un server | Usar primero, fallback |
| grpclb | Múltiples servers | Server-side load balancing |

### 8.3 Subchannel Management

```
Request 1 → Subchannel 1
Request 2 → Subchannel 2
Request 3 → Subchannel 3
...
```

---

## 9. Monitoring y Metrics

### 9.1 gRPC Metrics

| Métrica | Tipo | Descripción |
|--------|------|-------------|
| `grpc_client_calls_total` | Counter | Total llamadas |
| `grpc_client_latency_seconds` | Histogram | Latencia |
| `grpc_client_errors_total` | Counter | Errores |
| `grpc_client_retries_total` | Counter | Reintentos |

### 9.2 Prometheus Export

```yaml
# prometheus.yml
- job_name: 'grpc'
  static_configs:
    - targets: ['localhost:8888']
```

### 9.3 Distributed Tracing

```
X-Trace-ID: abc-123-def
```

El trace ID se propaga a través de la llamada gRPC.

---

## 10. TLS y Seguridad

### 10.1 Estado Actual

**Desarrollo**: TLS no habilitado (usePlaintext)

**Producción (Planeado)**:
- Certificate management (cert-manager)
- mTLS entreGateway y Agente

### 10.2 TLS Configuration

```java
// Para producción
ManagedChannelBuilder
    .forAddress(host, port)
    .useTransportSecurity()
    .sslContext(sslContext)
    .build();
```

### 10.3 mTLS (Planeado)

```
┌─────────────┐         ┌─────────────┐
│   Gateway  │◄───────►│   Agente   │
│  (Client)  │  mTLS   │  (Server) │
└─────────────┘         └─────────────┘

certificado de cliente → verificar en servidor
certificado de servidor → verificar en cliente
```

---

## 11. Ejemplos de Uso

### 11.1 Llamada Simple

```java
ChatRequest request = ChatRequest.newBuilder()
    .setPrompt("Hola")
    .setSessionId("session-1")
    .build();

ChatResponse response = blockingStub.chat(request);

return AgentResponse.builder()
    .success(response.getSuccess())
    .result(response.getResult())
    .metadata(response.getMetadataMap())
    .build();
```

### 11.2 Con Metadata

```java
Metadata metadata = new Metadata();
metadata.put("x-trace-id", traceId);
metadata.put("authorization", "Bearer " + token);

ChatRequest request = ChatRequest.newBuilder()
    .setPrompt("Hola")
    .build();

ChatResponse response = blockingStub.withMetadata(metadata)
    .chat(request);
```

### 11.3 Con Timeout Personalizado

```java
ChatRequest request = ChatRequest.newBuilder()
    .setPrompt("Mensaje largo...")  // 5000+ chars
    .build();

ChatResponse response = blockingStub
    .withDeadlineAfter(60, TimeUnit.SECONDS)
    .chat(request);
```

---

## 12. Troubleshooting

### 12.1 Problemas Comunes

| Problema | Causa | Solución |
|----------|------|----------|
| DEADLINE_EXCEDED | Timeout en backend | Aumentar timeout, check DB |
| UNAVAILABLE | Agente caído | Check logs, restart |
| UNIMPLEMENTED | Método no existe | Check proto version |
| RESOURCE_EXHAUSTED | Límites | Rate limiting |

### 12.2 Debugging

```bash
# Ver estado del channel
grpc-health-check serve -port=50051

# Test de conexión
grpcurl -plaintext localhost:50051 agentcloud.gemini.v1.GeminiAgentService/HealthCheck

# Listar métodos
grpcurl -plaintext localhost:50051 list agentcloud.gemini.v1.GeminiAgentService
```

---

## 13. Referencias

- [Architecture](./overview/architecture.md)
- [Endpoints](./endpoints/agent-rest.md)
- [Schemas](./schemas/request-response-models.md)