"""
BaseWatcher abstract class pattern for My AI Employee.
"""
from abc import ABC, abstractmethod
import logging
from utils.logger import setup_logger


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher implementations.
    Defines the standard interface for different types of watchers.
    """

    def __init__(self, name: str):
        """
        Initialize the base watcher.

        Args:
            name: Name of the watcher for identification and logging
        """
        self.name = name
        self.logger = setup_logger(f"watcher.{name}")
        self.is_running = False

    @abstractmethod
    def start(self):
        """
        Start the watcher. This method should be implemented by subclasses.
        """
        pass

    @abstractmethod
    def stop(self):
        """
        Stop the watcher. This method should be implemented by subclasses.
        """
        pass

    def health_check(self) -> dict:
        """
        Perform a health check on the watcher.

        Returns:
            Dictionary with health status information
        """
        return {
            "name": self.name,
            "is_running": self.is_running,
            "status": "healthy" if self.is_running else "stopped"
        }

    def log_event(self, event_type: str, details: dict = None):
        """
        Log a watcher event with standardized format.

        Args:
            event_type: Type of event (e.g., 'file_created', 'error', 'info')
            details: Additional details about the event
        """
        log_msg = f"Event: {event_type}"
        if details:
            log_msg += f" | Details: {details}"

        self.logger.info(log_msg)