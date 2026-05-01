# Text Processing Skill
## 1. Propósito
Procesar texto puntual sin semántica de conversación obligatoria.
## 2. Contexto
Soporta endpoint `/text` para tareas de transformación o generación rápida.
## 3. Responsabilidades
Normalizar entrada, invocar modelo, devolver resultado legible.
## 4. Entradas
`prompt` obligatorio.
## 5. Salidas
`result` textual y `success`.
## 6. Flujo
REST -> gRPC `ProcessText` -> Gemini -> respuesta.
## 7. Reglas
Validar tamaño y caracteres de control.
## 8. Casos de uso
Resúmenes, reformulación, extracción estructurada.
## 9. Dependencias
Model router (actualmente Gemini directo), gRPC, logging.
## 10. Errores
Prompt vacío, límite de tokens, upstream caído.
## 11. Criterios
Latencia y formato estable.
## 12. Mejoras
Plantillas por dominio y validación semántica de output.
