"""
Modern Fraud Validation Microservice

A Clean Architecture implementation that replaces the legacy COBOL VALFRAUD.cpy module.

This package provides fraud detection and validation services with:
- Zero GO TO statements
- Full type safety
- Immutable domain entities
- Comprehensive logging
- Configurable business rules
- High testability

Main entry point: FraudValidationService
"""

from .fraud_service import FraudValidationService, validate_transaction
from .domain.entities.client import Client
from .domain.entities.transaction import Transaction
from .domain.value_objects.transaction_type import TransactionType
from .application.dtos.validation_result import ValidationResult
from .infrastructure.config.fraud_config import FraudConfig

__version__ = "1.0.0"
__author__ = "Synapse-Z-Architect"

__all__ = [
    "FraudValidationService",
    "validate_transaction",
    "Client",
    "Transaction",
    "TransactionType",
    "ValidationResult",
    "FraudConfig",
]

# Made with Bob
