class ContractDomainError(Exception):
    """Base exception for contract domain errors."""


class ContractNotRenewableError(ContractDomainError):
    """Raised when a contract cannot be renewed."""


class ContractNotFoundError(ContractDomainError):
    """Raised when a contract does not exist."""
