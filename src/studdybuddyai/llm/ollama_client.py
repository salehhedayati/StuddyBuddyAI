from langchain_ollama import ChatOllama
from studdybuddyai.config.settings import settings
import os

from langsmith import Client
from langchain_core.tracers import LangChainTracer
from langchain_core.callbacks import CallbackManager

client = Client()   # auto-uses API key from env
tracer = LangChainTracer(project_name=os.getenv("LANGSMITH_PROJECT"))
callback_manager = CallbackManager([tracer])

def get_ollama_client():
    return ChatOllama(
        model=settings.OLLAMA_MODEL,
        base_url=settings.OLLAMA_URL,
        callbacks=[tracer],
        temperature=settings.OLLAMA_TEMPERATURE
    )