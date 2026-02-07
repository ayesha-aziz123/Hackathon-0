"""
Retry logic with exponential backoff for Silver Tier operations
"""
import asyncio
import time
import random
from typing import Callable, Any, Optional, Union, Tuple
from functools import wraps
from datetime import datetime, timedelta
import logging


class RetryHandler:
    """
    Handles retry logic with exponential backoff and configurable parameters
    """

    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,  # seconds
        max_delay: float = 3600.0,  # 1 hour max delay
        backoff_factor: float = 2.0,
        jitter: bool = True,
        allowed_exceptions: Tuple[type, ...] = (Exception,)
    ):
        """
        Initialize the retry handler
          
        Args:
            max_attempts: Maximum number of retry attempts
            base_delay: Initial delay between retries in seconds
            max_delay: Maximum delay between retries in seconds
            backoff_factor: Factor by which delay increases after each retry
            jitter: Whether to add random jitter to delays
            allowed_exceptions: Tuple of exceptions that trigger retries
        """
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.backoff_factor = backoff_factor
        self.jitter = jitter
        self.allowed_exceptions = allowed_exceptions

    def calculate_delay(self, attempt: int) -> float:
        """
        Calculate the delay for the given attempt number

        Args:
            attempt: Attempt number (0-indexed)

        Returns:
            Delay in seconds
        """
        if attempt == 0:
            return 0  # No delay on first attempt

        # Calculate exponential backoff
        delay = self.base_delay * (self.backoff_factor ** (attempt - 1))

        # Cap the delay at max_delay
        delay = min(delay, self.max_delay)

        # Add jitter if enabled
        if self.jitter:
            jitter_range = min(delay * 0.1, 1.0)  # Up to 10% or 1 second jitter
            delay += random.uniform(-jitter_range, jitter_range)
            delay = max(0, delay)  # Ensure non-negative delay

        return delay

    def execute_with_retry(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Tuple[bool, Any, Optional[Exception]]:
        """
        Execute a function with retry logic

        Args:
            func: Function to execute
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function

        Returns:
            Tuple of (success: bool, result: Any, exception: Optional[Exception])
        """
        last_exception = None

        for attempt in range(self.max_attempts):
            try:
                # Calculate and apply delay (except for first attempt)
                if attempt > 0:
                    delay = self.calculate_delay(attempt)
                    if delay > 0:
                        time.sleep(delay)

                # Execute the function
                result = func(*args, **kwargs)
                return True, result, None

            except self.allowed_exceptions as e:
                last_exception = e
                if attempt == self.max_attempts - 1:
                    # This was the last attempt
                    break
                # Otherwise, continue to next attempt
                continue

            except Exception as e:
                # Unexpected exception, don't retry
                return False, None, e

        # If we get here, all attempts failed
        return False, None, last_exception

    async def execute_with_retry_async(
        self,
        func,
        *args,
        **kwargs
    ) -> Tuple[bool, Any, Optional[Exception]]:
        """
        Execute an async function with retry logic

        Args:
            func: Async function to execute
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function

        Returns:
            Tuple of (success: bool, result: Any, exception: Optional[Exception])
        """
        last_exception = None

        for attempt in range(self.max_attempts):
            try:
                # Calculate and apply delay (except for first attempt)
                if attempt > 0:
                    delay = self.calculate_delay(attempt)
                    if delay > 0:
                        await asyncio.sleep(delay)

                # Execute the async function
                result = await func(*args, **kwargs)
                return True, result, None

            except self.allowed_exceptions as e:
                last_exception = e
                if attempt == self.max_attempts - 1:
                    # This was the last attempt
                    break
                # Otherwise, continue to next attempt
                continue

            except Exception as e:
                # Unexpected exception, don't retry
                return False, None, e

        # If we get here, all attempts failed
        return False, None, last_exception


def retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 3600.0,
    backoff_factor: float = 2.0,
    jitter: bool = True,
    allowed_exceptions: Tuple[type, ...] = (Exception,),
    logger: Optional[logging.Logger] = None
):
    """
    Decorator to add retry logic to a function

    Args:
        max_attempts: Maximum number of retry attempts
        base_delay: Initial delay between retries in seconds
        max_delay: Maximum delay between retries in seconds
        backoff_factor: Factor by which delay increases after each retry
        jitter: Whether to add random jitter to delays
        allowed_exceptions: Tuple of exceptions that trigger retries
        logger: Logger to use for logging retry attempts
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            retry_handler = RetryHandler(
                max_attempts=max_attempts,
                base_delay=base_delay,
                max_delay=max_delay,
                backoff_factor=backoff_factor,
                jitter=jitter,
                allowed_exceptions=allowed_exceptions
            )

            # Log the retry attempt if logger is provided
            if logger:
                logger.info(f"Attempting to execute {func.__name__}")

            success, result, exception = retry_handler.execute_with_retry(func, *args, **kwargs)

            if not success:
                if logger:
                    logger.error(f"Function {func.__name__} failed after {max_attempts} attempts: {exception}")
                raise exception

            return result

        return wrapper

    return decorator


def retry_async(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 3600.0,
    backoff_factor: float = 2.0,
    jitter: bool = True,
    allowed_exceptions: Tuple[type, ...] = (Exception,),
    logger: Optional[logging.Logger] = None
):
    """
    Decorator to add retry logic to an async function

    Args:
        max_attempts: Maximum number of retry attempts
        base_delay: Initial delay between retries in seconds
        max_delay: Maximum delay between retries in seconds
        backoff_factor: Factor by which delay increases after each retry
        jitter: Whether to add random jitter to delays
        allowed_exceptions: Tuple of exceptions that trigger retries
        logger: Logger to use for logging retry attempts
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            retry_handler = RetryHandler(
                max_attempts=max_attempts,
                base_delay=base_delay,
                max_delay=max_delay,
                backoff_factor=backoff_factor,
                jitter=jitter,
                allowed_exceptions=allowed_exceptions
            )

            # Log the retry attempt if logger is provided
            if logger:
                logger.info(f"Attempting to execute async {func.__name__}")

            success, result, exception = await retry_handler.execute_with_retry_async(func, *args, **kwargs)

            if not success:
                if logger:
                    logger.error(f"Async function {func.__name__} failed after {max_attempts} attempts: {exception}")
                raise exception

            return result

        return wrapper

    return decorator


# Pre-configured retry handlers for common use cases
HTTP_RETRY_HANDLER = RetryHandler(
    max_attempts=3,
    base_delay=1.0,
    max_delay=60.0,  # 1 minute max for HTTP requests
    backoff_factor=2.0,
    jitter=True,
    allowed_exceptions=(ConnectionError, TimeoutError, IOError)
)

DATABASE_RETRY_HANDLER = RetryHandler(
    max_attempts=5,
    base_delay=0.5,
    max_delay=30.0,  # 30 seconds max for DB operations
    backoff_factor=2.0,
    jitter=True,
    allowed_exceptions=(ConnectionError, TimeoutError, IOError)
)

API_RETRY_HANDLER = RetryHandler(
    max_attempts=3,
    base_delay=2.0,
    max_delay=120.0,  # 2 minutes max for API calls
    backoff_factor=3.0,
    jitter=True,
    allowed_exceptions=(ConnectionError, TimeoutError, IOError, ValueError)
)


# Example usage functions
def example_usage():
    """
    Example of how to use the retry functionality
    """
    import requests

    # Example 1: Using the decorator
    @retry(max_attempts=3, base_delay=1.0, logger=logging.getLogger(__name__))
    def unreliable_http_call(url):
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

    # Example 2: Using the retry handler directly
    def another_unreliable_call(url):
        handler = HTTP_RETRY_HANDLER
        success, result, exception = handler.execute_with_retry(requests.get, url)
        if success:
            result.raise_for_status()
            return result.json()
        else:
            raise exception

    # Example 3: Custom retry configuration
    custom_handler = RetryHandler(
        max_attempts=5,
        base_delay=0.5,
        backoff_factor=2.5,
        jitter=False
    )

    success, result, exception = custom_handler.execute_with_retry(
        some_risky_operation
    )

    if success:
        return result
    else:
        print(f"Operation failed after retries: {exception}")
        return None


def some_risky_operation():
    """
    Placeholder for a risky operation
    """
    pass