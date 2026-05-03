"""
Fraud Logger

This module provides structured logging for fraud detection operations.
Replaces DISPLAY statements from VALFRAUD.cpy with proper logging.
"""

import logging
from datetime import datetime
from typing import Any, Dict, Optional

from ...domain.entities.client import Client
from ...domain.entities.transaction import Transaction
from ...application.dtos.validation_result import ValidationResult


class FraudLogger:
    """
    Structured logger for fraud detection operations.
    
    This logger replaces the DISPLAY statements from VALFRAUD.cpy with
    structured logging that includes context and can be integrated with
    monitoring and alerting systems.
    
    Log levels:
    - DEBUG: Detailed validation steps
    - INFO: Normal operations (approvals)
    - WARNING: Rejections and suspicious activity
    - ERROR: System errors
    - CRITICAL: Security incidents
    """
    
    def __init__(self, name: str = __name__, level: int = logging.INFO):
        """
        Initialize the fraud logger.
        
        Args:
            name: Logger name (default: module name)
            level: Logging level (default: INFO)
        """
        self._logger = logging.getLogger(name)
        self._logger.setLevel(level)
        
        # Add console handler if no handlers exist
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)
    
    def _create_context(
        self,
        transaction: Optional[Transaction] = None,
        client: Optional[Client] = None,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Create a context dictionary for structured logging.
        
        Args:
            transaction: Transaction being validated
            client: Client associated with the transaction
            **kwargs: Additional context fields
            
        Returns:
            Dictionary with structured context
        """
        context: Dict[str, Any] = {
            'timestamp': datetime.now().isoformat()
        }
        
        if transaction:
            context.update({
                'transaction_id': transaction.transaction_id,
                'amount': str(transaction.amount),
                'transaction_type': transaction.transaction_type.value,
                'origin_account': transaction.origin_account,
                'destination_account': transaction.destination_account
            })
        
        if client:
            context.update({
                'client_id': client.client_id,
                'client_name': client.name,
                'is_fraud_protected': client.is_fraud_protected
            })
        
        context.update(kwargs)
        return context
    
    def log_validation_start(
        self,
        transaction: Transaction,
        client: Client
    ) -> None:
        """
        Log the start of fraud validation.
        
        Replaces: DISPLAY 'DEBUG: STARTING FRAUD VALIDATION'
        
        Args:
            transaction: Transaction being validated
            client: Client associated with the transaction
        """
        context = self._create_context(transaction=transaction, client=client)
        self._logger.info(
            "Starting fraud validation",
            extra={'context': context}
        )
    
    def log_high_risk_check(
        self,
        transaction: Transaction,
        threshold: str
    ) -> None:
        """
        Log high-risk amount check.
        
        Replaces: DISPLAY 'DEBUG: CHECKING HIGH-RISK AMOUNT'
        
        Args:
            transaction: Transaction being checked
            threshold: High-risk threshold value
        """
        context = self._create_context(
            transaction=transaction,
            threshold=threshold,
            is_high_risk=True
        )
        self._logger.debug(
            f"High-risk check: amount {transaction.amount} exceeds threshold {threshold}",
            extra={'context': context}
        )
    
    def log_low_risk_check(
        self,
        transaction: Transaction
    ) -> None:
        """
        Log low-risk amount check.
        
        Replaces: DISPLAY 'DEBUG: CHECKING LOW-RISK AMOUNT'
        
        Args:
            transaction: Transaction being checked
        """
        context = self._create_context(
            transaction=transaction,
            is_high_risk=False
        )
        self._logger.debug(
            f"Low-risk check: amount {transaction.amount}",
            extra={'context': context}
        )
    
    def log_approval(
        self,
        transaction: Transaction,
        client: Client,
        reason: str
    ) -> None:
        """
        Log transaction approval.
        
        Replaces: DISPLAY 'INFO: TRANSACTION APPROVED'
        
        Args:
            transaction: Approved transaction
            client: Client associated with the transaction
            reason: Reason for approval
        """
        context = self._create_context(
            transaction=transaction,
            client=client,
            approval_reason=reason
        )
        self._logger.info(
            f"Transaction approved: {reason}",
            extra={'context': context}
        )
    
    def log_rejection(
        self,
        transaction: Transaction,
        client: Client,
        reason: str
    ) -> None:
        """
        Log transaction rejection.
        
        Replaces: DISPLAY 'LOG: TRANSACTION FLAGGED AS POTENTIAL FRAUD'
        
        Args:
            transaction: Rejected transaction
            client: Client associated with the transaction
            reason: Reason for rejection
        """
        context = self._create_context(
            transaction=transaction,
            client=client,
            rejection_reason=reason
        )
        self._logger.warning(
            f"Transaction rejected: {reason}",
            extra={'context': context}
        )
    
    def log_fraud_protection_enabled(
        self,
        client: Client,
        transaction: Transaction
    ) -> None:
        """
        Log automatic fraud protection enablement.
        
        Args:
            client: Client for whom protection was enabled
            transaction: Transaction that triggered the enablement
        """
        context = self._create_context(
            transaction=transaction,
            client=client,
            action='fraud_protection_enabled'
        )
        self._logger.info(
            f"Fraud protection automatically enabled for client {client.client_id}",
            extra={'context': context}
        )
    
    def log_validation_result(
        self,
        result: ValidationResult,
        transaction: Transaction,
        client: Client
    ) -> None:
        """
        Log the final validation result.
        
        Args:
            result: Validation result
            transaction: Transaction that was validated
            client: Client associated with the transaction
        """
        context = self._create_context(
            transaction=transaction,
            client=client,
            response_code=result.response_code,
            is_approved=result.is_approved,
            message=result.message
        )
        
        if result.is_approved:
            self._logger.info(
                f"Validation completed: APPROVED",
                extra={'context': context}
            )
        else:
            self._logger.warning(
                f"Validation completed: REJECTED - {result.reason}",
                extra={'context': context}
            )
    
    def log_error(
        self,
        error: Exception,
        transaction: Optional[Transaction] = None,
        client: Optional[Client] = None
    ) -> None:
        """
        Log a validation error.
        
        Args:
            error: Exception that occurred
            transaction: Transaction being validated (if available)
            client: Client associated with the transaction (if available)
        """
        context = self._create_context(
            transaction=transaction,
            client=client,
            error_type=type(error).__name__,
            error_message=str(error)
        )
        self._logger.error(
            f"Validation error: {str(error)}",
            extra={'context': context},
            exc_info=True
        )
    
    def log_security_incident(
        self,
        incident_type: str,
        transaction: Transaction,
        client: Client,
        details: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log a security incident.
        
        Args:
            incident_type: Type of security incident
            transaction: Transaction involved in the incident
            client: Client involved in the incident
            details: Additional incident details
        """
        context = self._create_context(
            transaction=transaction,
            client=client,
            incident_type=incident_type,
            severity='CRITICAL'
        )
        
        if details:
            context.update(details)
        
        self._logger.critical(
            f"Security incident: {incident_type}",
            extra={'context': context}
        )
    
    def set_level(self, level: int) -> None:
        """
        Set the logging level.
        
        Args:
            level: Logging level (e.g., logging.DEBUG, logging.INFO)
        """
        self._logger.setLevel(level)
    
    def debug(self, message: str, **kwargs: Any) -> None:
        """Log a debug message with optional context."""
        self._logger.debug(message, extra={'context': kwargs})
    
    def info(self, message: str, **kwargs: Any) -> None:
        """Log an info message with optional context."""
        self._logger.info(message, extra={'context': kwargs})
    
    def warning(self, message: str, **kwargs: Any) -> None:
        """Log a warning message with optional context."""
        self._logger.warning(message, extra={'context': kwargs})
    
    def error(self, message: str, **kwargs: Any) -> None:
        """Log an error message with optional context."""
        self._logger.error(message, extra={'context': kwargs})
    
    def critical(self, message: str, **kwargs: Any) -> None:
        """Log a critical message with optional context."""
        self._logger.critical(message, extra={'context': kwargs})

# Made with Bob
