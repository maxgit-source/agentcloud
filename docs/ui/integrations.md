# Integraciones - Documentación Complete

## 1. Visión General

AgentCloud se integra con herramientas externas para expandir sus capacidades. Las principales integraciones incluyen: generación de imágenes (Nano Bananas), herramientas de desarrollo, y servicios de hosting.

## 2. Nano Bananas (Generación de Imágenes)

### 2.1 Propósito

Nano Bananas es un servicio de generación de imágenes que permite crear visuales stunning directamente desde DesidInf. Generates imágenes para backgrounds, UI elements, textures y más.

### 2.2 Configuración

```python
# ~/.agentcloud/config.json
{
    "integrations": {
        "nano_bananas": {
            "enabled": true,
            "api_key": "${NANO_API_KEY}",
            "default_style": "modern",
            "default_size": "1024x1024"
        }
    }
}
```

### 2.3 Variables de Entorno

```bash
export NANO_API_KEY="nano_xxxxxxxxxxxxx"
```

### 2.4 Uso Directo

```python
from agentcloud.integrations import NanoBananas

nano = NanoBananas(api_key="nano_xxx")

# Generar imagen
image = await nano.generate(
    prompt="Futuristic dashboard, cyan neon, dark theme, modern UI",
    style="realistic",
    size="1920x1080"
)

print(image.url)  # https://nano.fcdn.cloud/xxx.png
```

### 2.5 Uso desde DesidInf

```
# En DesidInf:

[🖼️ Generate Image]

# Prompt:
"Futuristic UI with neon cyan accents"

# Nano genera:
# [imagen generada]

# Aplicar a:
# • Fondo de hero ✓
# • Como card background()
# • En texture overlay()
```

---

## 3. Integración con Herramientas de Desarrollo

### 3.1 Git

```python
class GitIntegration:
    def __init__(self, repo_path: str = "."):
        self.repo = Repo(repo_path)
    
    async def status(self) -> GitStatus:
        """Ver estado del repositorio"""
        return self.repo.git_status()
    
    async def commit(self, message: str) -> str:
        """Hacer commit de cambios"""
        return await self.repo.git_commit(message)
    
    async def diff(self, file: str = None) -> str:
        """Ver diferencias"""
        return self.repo.git_diff(file)
    
    async def log(self, limit: int = 10) -> list[Commit]:
        """Ver historial de commits"""
        return self.repo.git_log(limit)
```

### 3.2 Docker

```python
class DockerIntegration:
    def __init__(self):
        self.client = docker.from_env()
    
    async def build(self, path: str, tag: str) -> str:
        """Construir imagen"""
        return self.client.build(path, tag)
    
    async def run(self, image: str, ports: dict) -> Container:
        """Ejecutar contenedor"""
        return self.client.run(image, ports=ports)
    
    async def logs(self, container: str) -> str:
        """Ver logs de contenedor"""
        return self.client.logs(container)
```

### 3.3 NPM/Node

```python
class NodeIntegration:
    def __init__(self, project_path: str):
        self.path = project_path
    
    async def install(self, packages: list[str] = None) -> str:
        """Install npm packages"""
        return await self.run_npm("install", packages)
    
    async def run_script(self, script: str) -> str:
        """Ejecutar script npm"""
        return await self.run_npm("run", [script])
    
    async def build(self) -> str:
        """Build del proyecto"""
        return await self.run_npm("run", ["build"])
```

---

## 4. Integración con Servicios Cloud

### 4.1 Vercel

```python
class VercelIntegration:
    def __init__(self, token: str):
        self.client = Vercel(token)
    
    async def deploy(self, path: str) -> Deployment:
        """Desplegar a Vercel"""
        return await self.client.deploy(path)
    
    async def list_deployments(self) -> list[Deployment]:
        """Listar despliegues"""
        return await self.client.deployments()
```

### 4.2 Netlify

```python
class NetlifyIntegration:
    def __init__(self, token: str, site_id: str = None):
        self.client = Netlify(token)
        self.site_id = site_id
    
    async def deploy(self, path: str) -> Deployment:
        """Desplegar a Netlify"""
        return await self.client.deploy(path, self.site_id)
```

### 4.3 AWS

```python
class AWSIntegration:
    def __init__(self, access_key: str, secret_key: str):
        self.s3 = S3Client(access_key, secret_key)
        self.ec2 = EC2Client(access_key, secret_key)
    
    async def upload_to_s3(self, bucket: str, path: str, data: bytes) -> str:
        """Subir archivo a S3"""
        return await self.s3.upload(bucket, path, data)
    
    async def deploy_ecs(self, service: str, image: str) -> str:
        """Desplegar a ECS"""
        return await self.ec2.deploy(service, image)
```

---

## 5. Integración con DB

### 5.1 PostgreSQL

```python
class PostgresIntegration:
    def __init__(self, connection_string: str):
        self.pool = asyncpg.create_pool(connection_string)
    
    async def query(self, sql: str) -> list[dict]:
        """Ejecutar query"""
        async with self.pool.acquire() as conn:
            return await conn.fetch(sql)
```

### 5.2 MongoDB

```python
class MongoIntegration:
    def __init__(self, uri: str):
        self.client = AsyncIOMotorClient(uri)
    
    async def find(self, collection: str, query: dict) -> list[dict]:
        """Find documents"""
        return await self.client[collection].find(query).to_list()
```

### 5.3 Redis

```python
class RedisIntegration:
    def __init__(self, host: str = "localhost", port: int = 6379):
        self.client = Redis(host, port)
    
    async def get(self, key: str) -> str:
        """Get value"""
        return await self.client.get(key)
    
    async def set(self, key: str, value: str, ex: int = None):
        """Set value"""
        await self.client.set(key, value, ex=ex)
```

---

## 6. Integración con APIs de IA

### 6.1 OpenAI

```python
class OpenAIIntegration:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
    
    async def chat(self, messages: list) -> Message:
        """Chat completion"""
        return await self.client.chat.completions.create(
            model="gpt-4o",
            messages=messages
        )
    
    async def embed(self, text: str) -> list[float]:
        """Get embeddings"""
        return await self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
```

### 6.2 Anthropic (Claude)

```python
class ClaudeIntegration:
    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
    
    async def chat(self, messages: list) -> Message:
        """Chat con Claude"""
        return await self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            messages=messages
        )
```

### 6.3 Google Gemini

```python
class GeminiIntegration:
    def __init__(self, api_key: str):
        self.client = genai.GenerativeModel('gemini-pro')
    
    async def chat(self, messages: list) -> Message:
        """Chat con Gemini"""
        response = await self.client.chat(messages)
        return response
```

---

## 7. Integraciones de Editor

### 7.1 VS Code

```python
class VSCodeIntegration:
    def __init__(self):
        self.workspace = vscode.workspace
    
    async def open_file(self, path: str):
        """Abrir archivo en VS Code"""
        await self.workspace.openDocument(path)
    
    async def run_command(self, command: str):
        """Ejecutar comando VS Code"""
        return await vscode.commands.execute_command(command)
```

### 7.2 GitHub

```python
class GitHubIntegration:
    def __init__(self, token: str):
        self.client = Github(token)
    
    async def create_issue(self, repo: str, title: str, body: str) -> Issue:
        """Crear issue en GitHub"""
        return await self.client.issues.create(repo, title, body)
    
    async def create_pr(self, repo: str, title: str, body: str) -> PR:
        """Crear pull request"""
        return await self.client.pulls.create(repo, title, body)
```

---

## 8. Configuración Global de Integraciones

```json
// ~/.agentcloud/config.json
{
    "integrations": {
        "nano_bananas": {
            "enabled": true,
            "api_key": "${NANO_API_KEY}"
        },
        "github": {
            "enabled": true,
            "token": "${GITHUB_TOKEN}"
        },
        "vercel": {
            "enabled": false,
            "token": "${VERCEL_TOKEN}"
        },
        "docker": {
            "enabled": true
        }
    }
}
```

---

## 9. Comandos de Integración

### 9.1 En Terminal

| Comando | Descripción |
|---------|-------------|
| `/integrations` | Ver integraciones activas |
| `/nano generate "prompt"` | Generar imagen |
| `/github create issue` | Crear issue |

### 9.2 En App

```
┌─────────────────────────────────────┐
│ 🧩 INTEGRACIONES                   │
├─────────────────────────────────────┤
│ ✓ Nano Bananas    [Generar]          │
│ ✓ GitHub           [Conectar]       │
│ ✓ Docker           [Conectar]      │
│ ○ Vercel          [Configurar]     │
│ ○ AWS             [Configurar]     │
└─────────────────────────────────────┘
```

---

## 10. Errores Comunes

| Error | Causa | Solución |
|-------|------|----------|
| NANO_API_ERROR | API key inválida | Verificar API key |
| INTEGRATION_DISABLED | Integración deshabilitada | Habilitar en config |
| SERVICE_UNAVAILABLE | Servicio caído | Usar fallback |

---

## 11. Metadatos

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: nano-bananas, github-api, boto3
- **Etiquetas**: integrations, external, services