import os
import sys
import logging
from concurrent import futures
from pathlib import Path

import grpc
import proto.agent_pb2 as agent_pb2
import proto.agent_pb2_grpc as agent_pb2_grpc

from loguru import logger

from src.config.settings import get_settings
from src.agents.multimodal.gemini_agent import GeminiMultimodalAgent

settings = get_settings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


class GeminiAgentServicer(agent_pb2_grpc.GeminiAgentServiceServicer):
    def __init__(self):
        self.agent = GeminiMultimodalAgent(api_key=settings.gemini_api_key)
        logger.info("Agente multimodal inicializado")

    def ProcessText(self, request, context):
        try:
            result = self.agent.process_text(request.prompt)
            return agent_pb2.TextResponse(
                result=result,
                success=True,
                error=""
            )
        except Exception as e:
            logger.error(f"Error en ProcessText: {e}")
            return agent_pb2.TextResponse(
                result="",
                success=False,
                error=str(e)
            )

    def ProcessImage(self, request, context):
        try:
            result = self.agent.process_image(request.image_path, request.prompt)
            return agent_pb2.ImageResponse(
                result=result,
                success=True,
                error=""
            )
        except Exception as e:
            logger.error(f"Error en ProcessImage: {e}")
            return agent_pb2.ImageResponse(
                result="",
                success=False,
                error=str(e)
            )

    def ExecuteTask(self, request, context):
        try:
            context_dict = dict(request.context) if request.context else {}
            result = self.agent.execute_task(request.task, context_dict)
            return agent_pb2.TaskResponse(
                result=result,
                success=True,
                error=""
            )
        except Exception as e:
            logger.error(f"Error en ExecuteTask: {e}")
            return agent_pb2.TaskResponse(
                result="",
                success=False,
                error=str(e)
            )

    def Chat(self, request, context):
        try:
            response = self.agent.chat(request.message, request.session_id)
            return agent_pb2.ConversationResponse(
                conversation_id=request.conversation_id,
                response=response,
                success=True,
                error=""
            )
        except Exception as e:
            logger.error(f"Error en Chat: {e}")
            return agent_pb2.ConversationResponse(
                conversation_id=request.conversation_id,
                response="",
                success=False,
                error=str(e)
            )

    def HealthCheck(self, request, context):
        return agent_pb2.HealthCheckResponse(
            healthy=True,
            status="RUNNING",
            version="1.0.0"
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    agent_pb2_grpc.add_GeminiAgentServiceServicer_to_server(
        GeminiAgentServicer(), server
    )
    
    server.add_insecure_port(f"{settings.grpc_host}:{settings.grpc_port}")
    server.start()
    
    logger.info(f"Servidor gRPC iniciado en {settings.grpc_host}:{settings.grpc_port}")
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        logger.info("Servidor detenido")
        server.stop(0)


if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    serve()