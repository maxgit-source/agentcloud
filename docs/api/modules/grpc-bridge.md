# Módulo gRPC Bridge
Puente entre REST y servicio IA Python.

Incluye estrategia de:
- timeouts/deadlines,
- retries con backoff,
- circuit breaker,
- traducción de errores gRPC->HTTP.

**Inferencia técnica razonable:** estas capacidades son necesarias por patrón de arquitectura, aunque no estén implementadas actualmente.
