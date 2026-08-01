"""Custom exception classes for application error handling."""


class BaseAppException(Exception):
    """Base exception class for all application errors."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ConfigurationError(BaseAppException):
    """Raised when there is an issue with application configuration."""

    pass


class DatasetNotFoundException(BaseAppException):
    """Raised when a required dataset file or directory is missing."""

    def __init__(self, file_path: str):
        message = f"Dataset file or directory not found at: {file_path}. Please upload the official competition dataset."
        super().__init__(message)
        self.file_path = file_path


class ValidationError(BaseAppException):
    """Raised when dataset schema or data content validation fails."""

    pass


class DatasetValidationException(ValidationError):
    """Raised when dataset schema or data content validation fails."""

    pass


class LoaderError(BaseAppException):
    """Raised when loading dataset files fails."""

    pass


class PipelineError(BaseAppException):
    """Raised when execution of a processing pipeline fails."""

    pass


class AIServiceError(BaseAppException):
    """Raised when an AI service operation encounters an error."""

    pass
