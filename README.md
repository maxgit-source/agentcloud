# Agente IA Multimodal - Arquitectura Completa

## Estructura del Proyecto

```
Escritorio/
├── python-agent/              # Agente IA (Python + Gemini)
│   ├── src/
│   │   ├── agents/           # Agentes IA
│   │   │   ├── multimodal/  # Agente Gemini multimodal
│   │   │   ├── skills/       # Integración skills externos
│   │   │   └── tools/        # Herramientas del agente
│   │   ├── services/         # Servicios de negocio
│   │   ├── grpc/            # Servidor gRPC
│   │   ├── models/          # Modelos de datos
│   │   ├── database/        # Capa de persistencia
│   │   │   ├── repositories/# Repositorios
│   │   │   └── entities/    # Entidades SQLAlchemy
│   │   ├── config/          # Configuración
│   │   └── utils/           # Utilidades
│   ├── tests/               # Pruebas
│   ├── pyproject.toml       # Configuración Python
│   └── requirements.txt     # Dependencias
│
├── java-spring/              # Backend Spring Boot
│   ├── src/main/
│   │   ├── java/com/agent/
│   │   │   ├── controller/  # REST Controllers
│   │   │   ├── service/    # Lógica de negocio
│   │   │   ├── grpc/       # Cliente gRPC
│   │   │   ├── model/      # DTOs
│   │   │   ├── repository/ # Repositorios JPA
│   │   │   ├── entity/     # Entidades
│   │   │   └── config/     # Configuración
│   │   └── resources/
│   │       ├── application.yml
│   │       └── db/migration/# Flyway migrations
│   ├── pom.xml
│   └── Dockerfile
│
├── shared/                   # Código compartido
│   ├── proto/               # Archivos .proto
│   ├── models/             # Modelos compartidos
│   └── scripts/            # Scripts de build
│
├── docker/                   # Docker Compose
│   ├── docker-compose.yml
│   ├── dockerfiles/
│   ├── postgres/
│   └── redis/
│
├── docs/                     # Documentación
│   ├── architecture/
│   ├── api/
│   └── skills/
│
└── laboratorio/             # Skills importados
    ├── awesome-agent-skills/
    ├── claude-skills/
    └── antigravity-awesome-skills/
```

## Comunicación

```
[Cliente] → [Java Spring REST] → [gRPC] → [Python Agent (Gemini)] → [PostgreSQL]
                                                       ↓
                                                   [Redis]
```

## Tech Stack

- **Python**: Gemini API, LangChain, gRPC, SQLAlchemy, FastAPI
- **Java**: Spring Boot 3.3, Spring AI, Spring Data JPA, gRPC
- **Base de datos**: PostgreSQL 16
- **Cache**: Redis 7
- **Docker**: Docker Compose

## Configuración

### Variables de entorno (.env)

```bash
# Python Agent
GEMINI_API_KEY=tu_api_key_aqui
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=agent_user
POSTGRES_PASSWORD=agent_password
POSTGRES_DB=agent_db

# Java Spring
SPRING_DATASOURCE_URL=jdbc:postgresql://localhost:5432/agent_db
SPRING_DATASOURCE_USERNAME=agent_user
SPRING_DATASOURCE_PASSWORD=agent_password
```

## Ejecución

### Desarrollo local

```bash
# 1. Iniciar servicios con Docker
cd docker
docker-compose up -d

# 2. Iniciar Python Agent
cd python-agent
source venv/bin/activate
python -m src.grpc.server

# 3. Iniciar Java Spring
cd java-spring
./mvnw spring-boot:run
```

### Producción

```bash
cd docker
docker-compose up --build
```

## API REST Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | /api/v1/agent/chat | Chat con el agente |
| POST | /api/v1/agent/text | Procesar texto |
| POST | /api/v1/agent/image | Analizar imagen |
| POST | /api/v1/agent/task | Ejecutar tarea |
| GET | /api/v1/agent/health | Health check |

## Puertos

| Servicio | Puerto |
|----------|--------|
| Python Agent (gRPC) | 50051 |
| Python Agent (REST) | 8000 |
| Java Spring | 8080 |
| PostgreSQL | 5432 |
| Redis | 6379 |