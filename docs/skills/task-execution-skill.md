# Task Execution Skill
## 1. Propósito
Resolver tareas orientadas a objetivo con contexto auxiliar.
## 2. Contexto
Conecta con endpoint `/task` y capacidad de automatización guiada.
## 3. Responsabilidades
Construir prompt de sistema + tarea + contexto, ejecutar modelo, devolver resultado.
## 4. Entradas
`task` obligatorio, `context` opcional key-value.
## 5. Salidas
Resultado textual y flags de estado.
## 6. Flujo
REST -> gRPC `ExecuteTask` -> agente `execute_task`.
## 7. Reglas
Contexto debe ser serializable y acotado.
## 8. Casos de uso
Checklist de release, plan de migración, propuesta de diseño.
## 9. Dependencias
Prompt de sistema, modelo Gemini, logging.
## 10. Errores
Contexto inconsistente, tarea ambigua, límite de salida.
## 11. Criterios
Respuesta accionable, coherente con contexto y sin fuga de secretos.
## 12. Mejoras
Integración con tools reales y ejecución verificada por simulación.
