"""
Ollama inference client wrapper.

Provides async interface to Ollama with structured output support via instructor.
All requests include timeout and error handling specific to offline deployments.
"""

from typing import Any, Optional, Type, TypeVar

import httpx
import instructor
from pydantic import BaseModel, ValidationError

from src.config import settings
from src.logging_setup import get_logger

logger = get_logger(__name__)

T = TypeVar("T", bound=BaseModel)


class OllamaClient:
    """
    Async Ollama inference client with instructor support for structured output.

    Attributes:
        base_url: Ollama server URL.
        timeout: Request timeout in seconds.
        model: Default model to use for inference.
        temperature: Sampling temperature (0.0 for deterministic).
        max_tokens: Maximum tokens in response.
    """

    def __init__(
        self,
        base_url: str = settings.ollama_base_url,
        timeout: int = settings.ollama_timeout_seconds,
        model: str = settings.default_model,
        temperature: float = settings.temperature,
        max_tokens: int = settings.max_tokens,
    ) -> None:
        """
        Initialize Ollama client.

        Args:
            base_url: Ollama server URL.
            timeout: Request timeout in seconds.
            model: Default model name.
            temperature: Sampling temperature.
            max_tokens: Maximum response tokens.
        """
        self.base_url = base_url
        self.timeout = timeout
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client: Optional[httpx.AsyncClient] = None

    async def _ensure_client(self) -> httpx.AsyncClient:
        """
        Lazily initialize async HTTP client.

        Returns:
            Async HTTP client.
        """
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
            )
        return self._client

    async def health_check(self) -> bool:
        """
        Check if Ollama server is accessible.

        Returns:
            True if server is responsive, False otherwise.
        """
        try:
            client = await self._ensure_client()
            response = await client.get("/api/tags")
            response.raise_for_status()
            logger.info("ollama_health_check", status="ok")
            return True
        except Exception as e:
            logger.error(
                "ollama_health_check_failed",
                error=str(e),
                url=self.base_url,
            )
            return False

    async def generate_text(
        self,
        prompt: str,
        model: Optional[str] = None,
    ) -> str:
        """
        Generate unstructured text from Ollama.

        Args:
            prompt: Input prompt.
            model: Model to use (defaults to self.model).

        Returns:
            Generated text.

        Raises:
            httpx.HTTPError: If Ollama request fails.
        """
        client = await self._ensure_client()
        model = model or self.model

        try:
            response = await client.post(
                "/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "temperature": self.temperature,
                    "num_predict": self.max_tokens,
                    "stream": False,
                },
            )
            response.raise_for_status()
            result = response.json()
            logger.info(
                "generate_text_success",
                model=model,
                prompt_length=len(prompt),
            )
            return result.get("response", "")
        except httpx.HTTPError as e:
            logger.error(
                "generate_text_failed",
                model=model,
                error=str(e),
            )
            raise

    async def generate_structured(
        self,
        prompt: str,
        output_schema: Type[T],
        model: Optional[str] = None,
    ) -> T:
        """
        Generate structured output using instructor.

        Generates text from Ollama and validates against Pydantic schema.
        Uses instructor for validation and error handling.

        Args:
            prompt: Input prompt.
            output_schema: Pydantic model for output validation.
            model: Model to use (defaults to self.model).

        Returns:
            Validated structured output.

        Raises:
            ValidationError: If output fails schema validation.
            httpx.HTTPError: If Ollama request fails.
        """
        model = model or self.model

        try:
            # Generate raw text from Ollama
            text_response = await self.generate_text(prompt, model)

            logger.info(
                "generate_structured_got_text",
                model=model,
                schema=output_schema.__name__,
                response_length=len(text_response),
            )

            # Try to parse as JSON and validate
            import json as json_lib
            try:
                # Extract JSON from response (might have markdown formatting)
                response_text = text_response.strip()
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.startswith("```"):
                    response_text = response_text[3:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]
                response_text = response_text.strip()

                data = json_lib.loads(response_text)
                # Validate against schema
                output = output_schema.model_validate(data)

                logger.info(
                    "generate_structured_success",
                    model=model,
                    schema=output_schema.__name__,
                    prompt_length=len(prompt),
                )
                return output

            except json_lib.JSONDecodeError as e:
                logger.error(
                    "generate_structured_json_error",
                    model=model,
                    schema=output_schema.__name__,
                    error=str(e),
                    response=response_text[:200],
                )
                raise ValidationError.from_exception_data(
                    output_schema.__name__,
                    [{"type": "json_parsing", "loc": (), "msg": str(e)}],
                )

        except ValidationError as e:
            logger.error(
                "generate_structured_validation_failed",
                model=model,
                schema=output_schema.__name__,
                errors=str(e),
            )
            raise
        except httpx.HTTPError as e:
            logger.error(
                "generate_structured_http_failed",
                model=model,
                error=str(e),
            )
            raise

    async def close(self) -> None:
        """Close the async HTTP client."""
        if self._client is not None:
            await self._client.aclose()

    async def __aenter__(self) -> "OllamaClient":
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.close()
