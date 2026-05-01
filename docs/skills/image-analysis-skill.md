# Image Analysis Skill
## 1. Propósito
Analizar imágenes entregadas por ruta de archivo y prompt contextual.
## 2. Contexto
Habilita endpoint `/image` y casos multimodales.
## 3. Responsabilidades
Verificar existencia de archivo, cargar imagen, ejecutar análisis, devolver resultado.
## 4. Entradas
`imagePath`, `prompt`.
## 5. Salidas
Descripción/análisis textual y estado.
## 6. Flujo
Validar path -> upload file -> generate_content -> respuesta.
## 7. Reglas
No permitir paths fuera de directorios autorizados (inferencia técnica razonable).
## 8. Casos de uso
OCR preliminar, inspección visual, clasificación semántica.
## 9. Dependencias
Filesystem contenedor, Gemini file upload.
## 10. Errores
Archivo inexistente, formato inválido, permisos FS.
## 11. Criterios
Errores distinguibles entre input inválido y fallo upstream.
## 12. Mejoras
Soporte entrada binaria/base64 y almacenamiento de artefactos.
