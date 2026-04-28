import os
import uuid
from typing import Dict, Any, Optional
from pathlib import Path

import google.generativeai as genai
from loguru import logger

from src.config.settings import get_settings
from src.database.repositories import ConversationRepository

settings = get_settings()


class GeminiMultimodalAgent:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.gemini_api_key
        if not self.api_key:
            raise ValueError("Se requiere API key de Google")
        
        genai.configure(api_key=self.api_key)
        
        self.model = genai.GenerativeModel(
            'gemini-2.0-flash',
            generation_config={
                'temperature': 0.7,
                'top_p': 0.95,
                'top_k': 40,
                'max_output_tokens': 2048,
            }
        )
        
        self.system_prompt = """Eres un agente multimodal avanzado construido con Google Gemini API.
Capaz de procesar texto, imágenes, audio y video.
Tienes acceso a herramientas para análisis profundo y generación de contenido."""
        
        self.chat = self.model.start_chat(history=[])
        self.conversation_repo = ConversationRepository()
        
        logger.info("Agente multimodal Gemini inicializado")

    def process_text(self, prompt: str) -> str:
        try:
            response = self.chat.send_message(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error procesando texto: {e}")
            raise

    def process_image(self, image_path: str, prompt: str = "Describe esta imagen") -> str:
        try:
            if not Path(image_path).exists():
                raise FileNotFoundError(f"Imagen no encontrada: {image_path}")
            
            image = genai.upload_file(path=image_path)
            response = self.model.generate_content([prompt, image])
            return response.text
        except Exception as e:
            logger.error(f"Error procesando imagen: {e}")
            raise

    def analyze_image(self, image_path: str, analysis_type: str = "general") -> Dict[str, Any]:
        prompts = {
            "general": "Analiza esta imagen en detalle",
            "objects": "Identifica todos los objetos en esta imagen",
            "text": "Extrae todo el texto visible en esta imagen",
            "faces": "Analiza los rostros y expresiones en esta imagen"
        }
        return {"result": self.process_image(image_path, prompts.get(analysis_type, prompts["general"]))}

    def chat(self, message: str, session_id: str) -> str:
        conversation_id = str(uuid.uuid4())
        
        try:
            response = self.process_text(message)
            
            self.conversation_repo.save_message(
                session_id=session_id,
                conversation_id=conversation_id,
                user_message=message,
                agent_response=response,
                model_used="gemini-2.0-flash"
            )
            
            return response
        except Exception as e:
            logger.error(f"Error en chat: {e}")
            raise

    def execute_task(self, task: str, context: Optional[Dict] = None) -> str:
        full_prompt = f"{self.system_prompt}\n\nTarea: {task}"
        if context:
            full_prompt += f"\nContexto: {context}"
        
        return self.process_text(full_prompt)