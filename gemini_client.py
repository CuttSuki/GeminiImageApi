from google import genai
from google.genai import errors, types
from httpx2 import TimeoutException
from PIL import Image


class GeminiError(RuntimeError):
    pass


class GeminiTimeoutError(GeminiError):
    pass


def generate_description(model: str, prompt: str, image: Image.Image) -> str | None:
    return _generate_content(model, [prompt, image])


def generate_text(model: str, prompt: str) -> str | None:
    config = types.GenerateContentConfig(
        http_options=types.HttpOptions(
            timeout=20_000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )
    return _generate_content(model, [prompt], config=config)


def _generate_content(
    model: str,
    contents: list[str | Image.Image],
    *,
    config: types.GenerateContentConfig | None = None,
) -> str | None:
    try:
        with genai.Client() as client:
            response = client.models.generate_content(model=model, contents=contents, config=config)
            return response.text
    except (TimeoutError, TimeoutException) as error:
        raise GeminiTimeoutError("The request to Gemini timed out.") from error
    except errors.APIError as error:
        raise GeminiError(f"Gemini returned HTTP {error.code}.") from error
    except Exception as error:
        # Client initialization, transport, and API errors use different types.
        raise GeminiError(f"Gemini request failed ({type(error).__name__}).") from error
