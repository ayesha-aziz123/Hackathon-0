"""
Watchers package for My AI Employee
"""
from watchers.filesystem_watcher import FilesystemWatcher
from watchers.gmail_watcher import GmailWatcher

__all__ = ['FilesystemWatcher', 'GmailWatcher']