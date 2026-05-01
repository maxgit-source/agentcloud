# Principios de diseño de API

1. **Contratos explícitos primero**: cada endpoint debe documentar validaciones obligatorias.
2. **Compatibilidad evolutiva**: cambios aditivos por versión `v1` hasta introducir `v2`.
3. **Errores accionables**: no solo mensajes libres; incluir `code`, `trace_id`, `hint`.
4. **Defensa por capas**: validación de entrada en REST y validación semántica en servicio.
5. **Observabilidad nativa**: correlación `request_id` de HTTP a gRPC.
6. **Seguridad por defecto**: secretos por variables, TLS interno, controles de tamaño de payload.
7. **Idempotencia explícita**: declarar endpoint por endpoint.
