"""OpenAI embeddings client with rate limiting and retry logic."""

import time
import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import openai
from openai import OpenAI
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log
)
import logging


logger = logging.getLogger(__name__)


class RateLimiter:
    """Token bucket rate limiter for API requests."""

    def __init__(
        self,
        requests_per_minute: int = 3000,
        tokens_per_minute: int = 1_000_000
    ):
        """
        Initialize rate limiter.

        Args:
            requests_per_minute: Maximum requests per minute
            tokens_per_minute: Maximum tokens per minute
        """
        self.requests_per_minute = requests_per_minute
        self.tokens_per_minute = tokens_per_minute

        self.request_timestamps = []
        self.token_usage = []

    def wait_if_needed(self, estimated_tokens: int = 1000) -> float:
        """
        Wait if rate limit would be exceeded.

        Args:
            estimated_tokens: Estimated tokens for the request

        Returns:
            Time waited in seconds
        """
        now = time.time()
        wait_time = 0

        # Clean old entries (older than 1 minute)
        cutoff = now - 60
        self.request_timestamps = [ts for ts in self.request_timestamps if ts > cutoff]
        self.token_usage = [(ts, tokens) for ts, tokens in self.token_usage if ts > cutoff]

        # Check request rate limit
        if len(self.request_timestamps) >= self.requests_per_minute:
            oldest_request = min(self.request_timestamps)
            wait_time = max(0, 60 - (now - oldest_request))

        # Check token rate limit
        recent_tokens = sum(tokens for _, tokens in self.token_usage)
        if recent_tokens + estimated_tokens > self.tokens_per_minute:
            if self.token_usage:
                oldest_token_time = min(ts for ts, _ in self.token_usage)
                token_wait = max(0, 60 - (now - oldest_token_time))
                wait_time = max(wait_time, token_wait)

        if wait_time > 0:
            logger.info(f"Rate limit reached, waiting {wait_time:.2f} seconds...")
            time.sleep(wait_time)

        # Record this request
        self.request_timestamps.append(time.time())
        self.token_usage.append((time.time(), estimated_tokens))

        return wait_time

    def record_usage(self, tokens: int):
        """
        Record actual token usage after request.

        Args:
            tokens: Actual tokens used
        """
        # Update the last entry with actual usage
        if self.token_usage:
            self.token_usage[-1] = (self.token_usage[-1][0], tokens)


class EmbeddingsClient:
    """Client for generating OpenAI embeddings with rate limiting."""

    def __init__(
        self,
        api_key: str,
        model: str = "text-embedding-3-large",
        requests_per_minute: int = 3000,
        tokens_per_minute: int = 1_000_000,
        max_retries: int = 5
    ):
        """
        Initialize embeddings client.

        Args:
            api_key: OpenAI API key
            model: Embedding model name
            requests_per_minute: Rate limit for requests
            tokens_per_minute: Rate limit for tokens
            max_retries: Maximum retry attempts for failed requests
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.rate_limiter = RateLimiter(requests_per_minute, tokens_per_minute)
        self.max_retries = max_retries

        # Statistics
        self.total_requests = 0
        self.total_tokens = 0
        self.total_wait_time = 0
        self.failed_requests = 0

    @retry(
        retry=retry_if_exception_type((
            openai.RateLimitError,
            openai.APITimeoutError,
            openai.APIConnectionError,
        )),
        wait=wait_exponential(multiplier=1, min=4, max=60),
        stop=stop_after_attempt(5),
        before_sleep=before_sleep_log(logger, logging.WARNING)
    )
    def embed_chunk(self, text: str, metadata: Optional[Dict] = None) -> Dict[str, any]:
        """
        Generate embedding for a single chunk of text.

        Args:
            text: Text to embed
            metadata: Optional metadata to include

        Returns:
            Dictionary with embedding and metadata
        """
        # Wait for rate limit if needed
        wait_time = self.rate_limiter.wait_if_needed(estimated_tokens=len(text) // 4)
        self.total_wait_time += wait_time

        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.model
            )

            embedding = response.data[0].embedding
            tokens_used = response.usage.total_tokens

            # Record actual usage
            self.rate_limiter.record_usage(tokens_used)
            self.total_requests += 1
            self.total_tokens += tokens_used

            result = {
                'embedding': embedding,
                'model': self.model,
                'tokens': tokens_used,
                'timestamp': datetime.now().isoformat(),
            }

            if metadata:
                result['metadata'] = metadata

            return result

        except Exception as e:
            self.failed_requests += 1
            logger.error(f"Failed to generate embedding: {e}")
            raise

    def embed_chunks(
        self,
        chunks: List[Dict[str, any]],
        progress_callback: Optional[callable] = None
    ) -> List[Dict[str, any]]:
        """
        Generate embeddings for multiple chunks.

        Args:
            chunks: List of chunk dictionaries
            progress_callback: Optional callback(current, total, chunk_info)

        Returns:
            List of embedding results
        """
        results = []
        total = len(chunks)

        for idx, chunk in enumerate(chunks, 1):
            try:
                # Prepare metadata
                metadata = {
                    'chunk_id': chunk['chunk_id'],
                    'tokens': chunk['tokens'],
                }

                if 'files' in chunk:
                    metadata['files'] = chunk['files']

                if 'start_line' in chunk:
                    metadata['start_line'] = chunk['start_line']
                    metadata['end_line'] = chunk['end_line']

                # Generate embedding
                result = self.embed_chunk(chunk['content'], metadata)
                results.append(result)

                # Progress callback
                if progress_callback:
                    progress_callback(idx, total, {
                        'chunk_id': chunk['chunk_id'],
                        'tokens': result['tokens'],
                    })

            except Exception as e:
                logger.error(f"Failed to embed chunk {chunk['chunk_id']}: {e}")
                # Continue with next chunk
                continue

        return results

    def save_embeddings(
        self,
        embeddings: List[Dict[str, any]],
        output_path: Path,
        format: str = 'jsonl'
    ):
        """
        Save embeddings to file.

        Args:
            embeddings: List of embedding dictionaries
            output_path: Output file path
            format: Output format ('json' or 'jsonl')
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format == 'jsonl':
            with open(output_path, 'w', encoding='utf-8') as f:
                for emb in embeddings:
                    f.write(json.dumps(emb) + '\n')
        else:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(embeddings, f, indent=2)

        logger.info(f"Saved {len(embeddings)} embeddings to {output_path}")

    def get_statistics(self) -> Dict[str, any]:
        """
        Get client statistics.

        Returns:
            Statistics dictionary
        """
        return {
            'total_requests': self.total_requests,
            'total_tokens': self.total_tokens,
            'total_wait_time': self.total_wait_time,
            'failed_requests': self.failed_requests,
            'avg_tokens_per_request': (
                self.total_tokens / self.total_requests
                if self.total_requests > 0 else 0
            ),
        }
