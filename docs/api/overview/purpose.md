# Propósito de la API

## Contexto
AgentCloud se construye como un backend Java que delega capacidad cognitiva a un agente Python multimodal vía gRPC. La API cumple la función de frontera de producto: convierte necesidades de cliente en operaciones seguras, auditables y observables.

## Alcance funcional
- Operaciones de interacción conversacional.
- Procesamiento de texto e imágenes.
- Ejecución de tareas con contexto.
- Comprobación de salud de la cadena completa.

## Objetivos técnicos
- Ocultar detalles de proveedor IA al consumidor externo.
- Asegurar contratos estables incluso si cambian modelos internos.
- Permitir añadir validación, autenticación y rate limiting sin romper clientes.

## No objetivos actuales
- Streaming bidireccional al cliente final.
- Gestión multi-tenant formal.
- Política de permisos por recurso (aún no implementada).

## Inferencias técnicas razonables
- Se infiere que la capa REST será la interfaz oficial de producto, porque existe `AgentController` con prefijo `/api/v1/agent` y DTOs específicos.
- Se infiere que gRPC se mantendrá interno por topología y configuración de docker.
