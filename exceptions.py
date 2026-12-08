"""Custom exceptions so every failure mode is explicit and catchable."""


class TaskError(Exception):
    """Base class for all application errors."""


class ValidationError(TaskError):
    """Raised when user input fails a validation rule."""


class TaskNotFoundError(TaskError):
    """Raised when a task ID does not exist."""


class StorageError(TaskError):
    """Raised when reading/writing the data file fails."""
