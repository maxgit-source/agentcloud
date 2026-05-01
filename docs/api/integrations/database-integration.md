# Integración con base de datos
La persistencia de conversaciones se ejecuta del lado Python usando SQLAlchemy.

Riesgo: doble definición de esquema (Flyway en Java y modelos Python). Debe existir ownership claro.
