# AI Providers Skill - Proveedores de Inteligencia Artificial

## 1. Propósito

Esta skill permite al agente conectarse a múltiples proveedores de modelos de lenguaje (LLMs) para procesamiento cognitivo. El agente debe ser políglota en cuanto a cerebros artificiales, soportando diferentes proveedores, configuraciones y credenciales simultáneamente.

## 2. Contexto

En el ecosistema actual de IA, ningún proveedor es universally superior. Cada uno tiene fortalezas específicas:
- Gemini: multimodalidad nativa, código
- OpenAI: generalidad, herramientas
- Claude: razonamiento largo, análisis profundo
- Kimi (ByteDance): eficiencia para chino

El agente debe poder elegir el mejor cerebro según la tâche y las credenciales disponibles del usuario.

## 3. Responsabilidades Principales

### 3.1 Gestión de Proveedores

**Registro de proveedores disponibles**:
```python
PROVIDERS = {
    "gemini": {
        "class": GeminiProvider,
        "models": ["gemini-2.0-flash", "gemini-2.0-pro", "gemini-1.5-pro"],
        "auth_type": "api_key",
        "multimodal": True,
        "supports_streaming": True,
        "supports_tools": True,
    },
    "openai": {
        "class": OpenAIProvider,
        "models": ["gpt-4o", "gpt-4o-mini", "o1", "o1-mini"],
        "auth_type": "api_key",
        "multimodal": True,
        "supports_streaming": True,
        "supports_tools": True,
    },
    "claude": {
        "class": ClaudeProvider,
        "models": ["claude-3-5-sonnet", "claude-3-opus", "claude-3-haiku"],
        "auth_type": "api_key",
        "multimodal": True,
        "supports_streaming": True,
        "supports_tools": True,
    },
    "kimi": {
        "class": KimiProvider,
        "models": ["kimi-completion", "kimi Reasoning"],
        "auth_type": "api_key",
        "multimodal": True,
        "supports_streaming": True,
        "supports_tools": False,
    },
}
```

### 3.2 Autenticación

**Métodos soportados**:

| Proveedor | API Key | OAuth | Bearer Token |
|-----------|--------|-------|-------------|
| Gemini | ✓ | - | - |
| OpenAI | ✓ | ✓ | - |
| Claude | ✓ | - | - |
| Kimi | ✓ | - | - |

**Configuración por usuario**:
```python
class ProviderCredentials:
    provider: str           # "gemini", "openai", "claude", "kimi"
    api_key: str          # Clave de API
    organization: str     # Para orgs de OpenAI
    project_id: str       # Para GCP
    base_url: str         # Para endpoints personalizados
    timeout: int          # Timeout en segundos
    max_retries: int     # Reintentos
```

### 3.3 Selección de Modelo

**Estrategia de selección**:
```python
def select_model(
    task: str,
    available_providers: list[ProviderCredentials],
    preferences: dict
) -> tuple[Provider, Model]:
    # Por defecto: Gemini
    if task in ["code", "multimodal", "vision"]:
        return select_gemini()
    
    # Análisis profundo
    if task in ["analysis", "research", "writing"]:
        return select_claude()
    
    # General
    if task == "general":
        return select_openai()
    
    # Eficiencia
    if task == "fast":
        return select_fast_model()
    
    # Por preferencia de usuario
    if preferences.get("preferred_provider"):
        return get_provider(preferences["preferred_provider"])
```

### 3.4 Unificación de Interface

**Interface común**:
```python
class BaseLLMProvider(ABC):
    @abstractmethod
    def complete(
        self,
        messages: list[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs
    ) -> CompletionResult:
        pass
    
    @abstractmethod
    def stream(
        self,
        messages: list[Message],
        model: str,
        **kwargs
    ) -> Generator[Chunk, None, None]:
        pass
    
    @abstractmethod
    def count_tokens(self, text: str, model: str) -> int:
        pass
    
    @abstractmethod
    def get_embedding(self, text: str, model: str) -> list[float]:
        pass
```

### 3.5 Fallback Automático

**Lógica de fallback**:
```python
async def complete_with_fallback(
    messages: list[Message],
    preferred: str,
    fallback_order: list[str]
) -> CompletionResult:
    errors = []
    
    for provider_name in [preferred] + fallback_order:
        try:
            provider = get_provider(provider_name)
            result = await provider.complete(messages)
            return result
        except RateLimitError as e:
            errors.append((provider_name, e))
            continue  # Probar siguiente
        except AuthenticationError as e:
            errors.append((provider_name, e))
            break  # No continuar con auth errors
    
    raise AllProvidersFailed(errors)
```

## 4. Entradas Esperadas

- `selected_provider`: proveedor preferido
- `fallback_providers`: lista de fallback
- `messages`: historial de conversación
- `model`: modelo específico (opcional)
- `temperature`, `max_tokens`: parámetros
- `credentials`: api_keys del usuario

## 5. Salidas Esperadas

- `content`: texto generado
- `usage`: tokens consumidos
- `model`: modelo usado
- `provider`: proveedor usado
- `latency`: tiempo de respuesta

## 6. Flujo Operativo

```
1. Recibir request con provider preference
2. Validar credenciales disponibles
3. Seleccionar modelo apropiado
4. Intentar completition
5. Si error → retry con fallback
6. Devolver resultado con metadatos
7. Registrar uso para métricas
```

## 7. Proveedores Específicos

### 7.1 Gemini (Google)

```python
class GeminiProvider(BaseLLMProvider):
    BASE_URL = "https://generativelanguage.googleapis.com/v1"
    
    def __init__(self, credentials: ProviderCredentials):
        self.client = genai.GenerativeModel(
            credentials.api_key,
            base_url=credentials.base_url or self.BASE_URL
        )
    
    async def complete(self, messages: list[Message], **kwargs) -> CompletionResult:
        response = await self.client.chat.completions.create(
            model=kwargs.get("model", "gemini-2.0-flash"),
            messages=messages,
            temperature=kwargs.get("temperature", 0.7),
            max_output_tokens=kwargs.get("max_tokens", 4096),
        )
        return CompletionResult(
            content=response.content[0].text,
            model=response.model,
            usage=response.usage,
            provider="gemini"
        )
```

**Modelos disponibles**:
- `gemini-2.0-flash`: Rápido, económico
- `gemini-2.0-pro`: Balanceado
- `gemini-1.5-pro`: Multimodal nativo
- `gemini-1.5-flash-8b`: Muy rápido

### 7.2 OpenAI

```python
class OpenAIProvider(BaseLLMProvider):
    def __init__(self, credentials: ProviderCredentials):
        self.client = OpenAI(
            api_key=credentials.api_key,
            organization=credentials.organization,
            base_url=credentials.base_url,
            timeout=credentials.timeout,
            max_retries=credentials.max_retries
        )
    
    async def complete(self, messages: list[Message], **kwargs) -> CompletionResult:
        response = await self.client.chat.completions.create(
            model=kwargs.get("model", "gpt-4o"),
            messages=messages,
            temperature=kwargs.get("temperature", 0.7),
            max_completion_tokens=kwargs.get("max_tokens", 4096),
            **kwargs
        )
```

**Modelos disponibles**:
- `o1`: Reasoning avanzado
- `o1-mini`: Reasoning rápido
- `gpt-4o`: General
- `gpt-4o-mini`: Rápido

### 7.3 Claude (Anthropic)

```python
class ClaudeProvider(BaseLLMProvider):
    def __init__(self, credentials: ProviderCredentials):
        self.client = Anthropic(
            api_key=credentials.api_key,
            base_url=credentials.base_url,
            timeout=credentials.timeout,
            max_retries=credentials.max_retries
        )
    
    async def complete(self, messages: list[Message], **kwargs) -> CompletionResult:
        response = await self.client.messages.create(
            model=kwargs.get("model", "claude-3-5-sonnet-20241022"),
            max_tokens=kwargs.get("max_tokens", 4096),
            system=kwargs.get("system"),
            messages=messages,
            temperature=kwargs.get("temperature", 0.7),
        )
```

**Modelos disponibles**:
- `claude-3-opus`: Premium
- `claude-3-5-sonnet`: Balanceado
- `claude-3-haiku`: Rápido

### 7.4 Kimi (ByteDance)

```python
class KimiProvider(BaseLLMProvider):
    BASE_URL = "https://api.moonshot.cn/v1"
    
    def __init__(self, credentials: ProviderCredentials):
        self.client = OpenAI(
            api_key=credentials.api_key,
            base_url=credentials.base_url or self.BASE_URL
        )
    
    async def complete(self, messages: list[Message], **kwargs) -> CompletionResult:
        response = await self.client.chat.completions.create(
            model=kwargs.get("model", "moonshot-v1-8k"),
            messages=messages,
            temperature=kwargs.get("temperature", 0.7),
        )
```

**Modelos disponibles**:
- `moonshot-v1-8k`: 8k contexto
- `moonshot-v1-32k`: 32k contexto  
- `moonshot-v1-128k`: 128k contexto
- `kimi-reasoning`: Reasoning

## 8. Criterios de Selección

| Tarea | Proveedor Sugerido | Razón |
|------|------------------|-------|
| Código | Gemini | Optimizado para código |
| Multimodal | Gemini/OpenAI | Integración native |
| Análisis profundo | Claude | Contexto largo |
| Escritura creativa | Claude | Calidad de output |
| Investigación | OpenAI | Herramientas |
| Rápido/Económico | Gemini Flash/Kimi | Costo |
| Razonamiento | OpenAI o1 | Reasoning |

## 9. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| INVALID_API_KEY | Clave inválida | Verificar credenciales |
| RATE_LIMIT_EXCEEDED | Cuota agotada | Usar fallback |
| MODEL_NOT_FOUND | Modelo no existe | Usar default |
| CONTEXT_LENGTH_EXCEEDED | Contexto muy largo | Truncar historial |
| PROVIDER_UNAVAILABLE | Proveedor caído | Fallback automático |

## 10. Métricas

| Métrica | Descripción |
|--------|-------------|
| `provider_calls_total` | Llamadas por proveedor |
| `provider_latency_seconds` | Latencia por proveedor |
| `provider_errors_total` | Errores por proveedor |
| `provider_cost_estimated` | Costo estimado |

## 11. Metadatos de Skill

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: genai, openai, anthropic
- **Tags**: providers, llm, ai, multimodal