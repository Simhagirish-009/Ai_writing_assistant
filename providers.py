"""Thin wrappers around the OpenAI and Gemini APIs.

Both functions take the same inputs and return plain text, so the rest of
the app never needs to know which provider is in use.
"""
import os
import sys
import time

try:  # optional: load keys from a .env file
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Override with env vars if model names change: WRITER_OPENAI_MODEL, WRITER_GEMINI_MODEL
DEFAULT_MODELS = {
    "openai": os.getenv("WRITER_OPENAI_MODEL", "gpt-4o-mini"),
    "gemini": os.getenv("WRITER_GEMINI_MODEL", "gemini-3.8-flash"),
}

PROVIDERS = tuple(DEFAULT_MODELS)


class ProviderError(Exception):
    """Raised for missing keys, missing packages, or API failures."""


def _require_key(name: str) -> str:
    key = os.getenv(name)
    if not key:
        raise ProviderError(
            f"{name} is not set. Add it to your environment or a .env file."
        )
    return key


def _openai(system, prompt, temperature, model, max_tokens):
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise ProviderError("Run: pip install openai") from exc

    client = OpenAI(api_key=_require_key("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        max_completion_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content or ""


def _gemini(system, prompt, temperature, model, max_tokens):
    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise ProviderError("Run: pip install google-genai") from exc

    client = genai.Client(api_key=_require_key("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system,
            temperature=temperature,
            max_output_tokens=max_tokens,
        ),
    )
    return response.text or ""


RETRYABLE = ("503", "UNAVAILABLE", "overloaded", "high demand", "502", "504")
MAX_ATTEMPTS = 4  # 1 try + 3 retries, waiting 2s, 4s, 8s


def generate(provider, system, prompt, temperature, model=None, max_tokens=1500):
    """Send a prompt to the chosen provider and return the text reply.

    Temporary overloads (503 etc.) are retried with a growing delay.
    Permanent errors (bad key, no credits, wrong model) fail immediately.
    """
    if provider not in PROVIDERS:
        raise ProviderError(f"Unknown provider '{provider}'. Use: {', '.join(PROVIDERS)}")
    model = model or DEFAULT_MODELS[provider]
    fn = _openai if provider == "openai" else _gemini
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return fn(system, prompt, temperature, model, max_tokens)
        except ProviderError:
            raise
        except Exception as exc:  # network errors, rate limits, bad model name...
            temporary = any(t in str(exc) for t in RETRYABLE)
            if temporary and attempt < MAX_ATTEMPTS:
                wait = 2 ** attempt
                print(f"{provider} is busy, retrying in {wait}s "
                      f"(attempt {attempt}/{MAX_ATTEMPTS - 1})...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise ProviderError(f"{provider} request failed: {exc}") from exc