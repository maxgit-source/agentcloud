# Flujo de autenticación

## Estado actual
No se observan controles explícitos de autenticación en `AgentController`.

## Estado objetivo (inferencia técnica razonable)
1. Cliente obtiene token JWT/OAuth2.
2. API valida firma, expiración y scopes.
3. Se propaga identidad mínima al servicio y telemetría.

## Criterios
- Endpoints de escritura requieren token válido.
- `health` puede quedar público o protegido por red interna.
