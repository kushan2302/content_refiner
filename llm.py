import os
import random
from typing import List, Dict, Iterator
from abc import ABC, abstractmethod


from openai import AsyncAzureOpenAI  # official SDK
from openai import AzureOpenAI  # official SDK

from dotenv import load_dotenv
load_dotenv()

# ========= Base Class =========
class BaseProvider(ABC):
    @abstractmethod
    def invoke(self, messages) : ...
    @abstractmethod
    def stream(self, messages): ...
    @abstractmethod
    def create_message(self, system_prompt, history, user_prompt, context=None) -> List[Dict]: ...


# ========= Azure Provider =========
class AzureProvider(BaseProvider):
    def __init__(self, endpoint: str, api_key: str, api_version: str, model: str):
        self.client = AsyncAzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version
        )
        self.client_ns = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version
        )

        self.model = model
        self.input_token = None
        self.output_tokens = None

    def invoke(self, messages):
        response = self.client_ns.chat.completions.create(
            model=self.model,
            messages=messages
        )
        answer = response.choices[0].message.content
        self.output_tokens = response.usage.completion_tokens
        self.input_token = response.usage.prompt_tokens
        return {"chunk": answer}

    def stream(self, messages):
        response = self.client_ns.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=True,
            stream_options={"include_usage": True}
        )
        for event in response:
            for choice in event.choices:
                delta = choice.delta.content
                if delta:
                    yield {"chunk": delta,"input_token": self.input_token, "output_tokens":self.output_tokens}

        if hasattr(event, 'usage'):
            self.output_tokens = event.usage.completion_tokens
            self.input_token = event.usage.prompt_tokens
            print("input_tokens,output_tokens", self.input_token, self.output_tokens)
            yield {"chunk": "","input_token": self.input_token, "output_tokens":self.output_tokens}

    def create_message(self, system_prompt, history, user_prompt, context=None):
        messages = [{"role": "system", "content": system_prompt}]

        for h in history or []:
            if h["role"].upper() == "USER":
                messages.append({"role": "user", "content": h["query"]})
            elif h["role"].upper() == "ASSISTANT":
                messages.append({"role": "assistant", "content": h["answer"]})


        messages.append({"role": "user", "content": user_prompt})
        return messages


MODEL_CONFIG = {
                    "generate_product_content": {
                        "provider": "azure",
                        "api_key": os.getenv('AZURE_OPENAI_API_KEY'),
                        "api_version": os.getenv('AZURE_API_VERSION', '2023-05-15'),
                        "endpoint": os.getenv('AZURE_OPENAI_ENDPOINT'),
                        "model": os.getenv('AZURE_MODEL_NAME', 'gpt-4o')
                    },
                }

def _get_provider(task: str) -> BaseProvider:
    cfg = MODEL_CONFIG[task]
    if cfg["provider"] == "azure":
        return AzureProvider(cfg["endpoint"], cfg["api_key"], cfg["api_version"], cfg["model"])
    # add AWSProvider
    raise ValueError(f"Unknown provider: {cfg['provider']}")

def centralize_chat(task,history, system_prompt, user_prompt, context=None, stream=False):
    provider = _get_provider(task)
    messages = provider.create_message(system_prompt, history, user_prompt, context)
    if stream:
        print("Stream response")
        for chunk in provider.stream(messages):
            # print(chunk, end="", flush=True)
            yield chunk
    else:
         yield provider.invoke(messages)