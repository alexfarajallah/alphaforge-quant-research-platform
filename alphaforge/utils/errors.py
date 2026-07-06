"""Domain-specific exceptions."""


class AlphaForgeError(Exception):
    """Base exception for AlphaForge failures."""


class DataValidationError(AlphaForgeError):
    """Raised when market data is malformed."""


class FactorNotFoundError(AlphaForgeError):
    """Raised when a requested factor is not registered."""


class BacktestError(AlphaForgeError):
    """Raised when a backtest cannot be executed safely."""


class ArtifactNotFoundError(AlphaForgeError):
    """Raised when a research artifact cannot be found."""
