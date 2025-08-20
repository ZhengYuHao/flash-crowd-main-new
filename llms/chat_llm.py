import openai
import asyncio
import random
from typing import List, Dict, Optional, Union
from core.conf import settings
from openai import AsyncOpenAI


class ChatLLM:
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the ChatLLM instance.

        Args:
            config: Optional configuration dictionary that can override settings
                   (e.g., {'model': 'gpt-4', 'timeout': 30})
        """
        self.config = config or {}
        self.client = None
        self.timeout = self.config.get('timeout', 45)
        self._initialize_client()

    def _initialize_client(self):
        """Initialize the OpenAI client with proper configuration."""
        api_keys = settings.OPENAI_API_KEY
        api_key = random.choice(api_keys) if isinstance(api_keys, list) else api_keys

        self.client = AsyncOpenAI(
            base_url=self.config.get('base_url', settings.OPENAI_BASE_URL),
            api_key=api_key,
            timeout=self.timeout
        )

    async def process_message(
            self,
            messages: List[Dict[str, str]],
            model: Optional[str] = None,
            temperature: Optional[float] = None,
            max_tokens: Optional[int] = None,
            stream: bool = False
    ) -> Union[str, None]:
        """
        Process chat messages using OpenAI's API.

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Override the default model if provided
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum number of tokens to generate
            stream: Whether to stream the response

        Returns:
            The content of the response message or None if error occurs
        """
        try:
            # Create completion with error handling
            response = await self.client.chat.completions.create(
                model=model or self.config.get('model', settings.OPENAI_MODEL),
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )

            if stream:
                # Handle streaming response
                return self._handle_stream_response(response)
            else:
                return response.choices[0].message.content

        except asyncio.TimeoutError:
            print(f"Request timed out after {self.timeout} seconds")
        except openai.APIConnectionError as e:
            print(f"Connection error: {e}")
        except openai.RateLimitError as e:
            print(f"Rate limit exceeded: {e}")
        except openai.APIStatusError as e:
            print(f"API status error: {e.status_code} - {e.response}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

        return None

    async def _handle_stream_response(self, response_stream):
        """
        Handle streaming responses from the API.

        Args:
            response_stream: The streaming response object

        Returns:
            Concatenated content from all stream chunks
        """
        full_content = []
        async for chunk in response_stream:
            if chunk.choices[0].delta.content:
                full_content.append(chunk.choices[0].delta.content)
        return "".join(full_content)

# Example usage:
# config = {'model': 'gpt-4', 'timeout': 45}
# chat_llm = ChatLLM(config=config)
# response = await chat_llm.process_message([{"role": "user", "content": "Hello!"}])