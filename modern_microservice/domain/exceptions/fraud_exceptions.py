"""
Fraud Detection Exceptions

This module defines custom exceptions for fraud detection business rules.
These exceptions replace the GO TO error handling patterns from VALFRAUD.cpy.
"""

from typing import Optional


class FraudValidationException(Exception):
    """
    Base exception for all fraud validation errors.
    
    This is the parent class for all fraud-related exceptions in the system.
    """
    
    def __init__(self, message: str, code: int = 500):
        """
        Initialize the fraud validation exception.
        
        Args:
            message: Human-readable error message
            code: HTTP-style response code (default: 500)
        """
        super().__init__(message)
        self.message = message
        self.code = code


class FraudDetectedException(FraudValidationException):
    """
    Raised when a transaction is flagged as fraudulent.
    
    This exception replaces the GO TO 1300-REJECT-TRANSACTION pattern
    from VALFRAUD.cpy and provides structured error information.
    
    Attributes:
        reason: Specific reason for fraud detection
        code: Response code (default: 403 Forbidden)
        transaction_id: Optional transaction identifier for logging
    """
    
    def __init__(
        self, 
        reason: str, 
        code: int = 403,
        transaction_id: Optional[str] = None
    ):
        """
        Initialize the fraud detected exception.
        
        Args:
            reason: Specific reason why the transaction was flagged
            code: HTTP-style response code (default: 403 Forbidden)
            transaction_id: Optional transaction identifier for audit trail
            
        Example:
            >>> raise FraudDetectedException(
            ...     reason="HIGH AMOUNT WITHOUT PROTECTION",
            ...     transaction_id="TRX-12345"
            ... )
        """
        message = f"Transaction rejected: {reason}"
        if transaction_id:
            message = f"{message} (Transaction ID: {transaction_id})"
        
        super().__init__(message, code)
        self.reason = reason
        self.transaction_id = transaction_id


class HighRiskTransactionException(FraudDetectedException):
    """
    Raised when a high-risk transaction is rejected.
    
    This exception specifically handles the business rule R2 from VALFRAUD.cpy:
    - High-risk transactions (amount > 5000) without fraud protection are rejected
    """
    
    def __init__(
        self, 
        amount: str,
        transaction_id: Optional[str] = None
    ):
        """
        Initialize the high-risk transaction exception.
        
        Args:
            amount: The transaction amount that triggered the high-risk flag
            transaction_id: Optional transaction identifier
            
        Example:
            >>> raise HighRiskTransactionException(
            ...     amount="6000.00",
            ...     transaction_id="TRX-12345"
            ... )
        """
        reason = f"HIGH AMOUNT WITHOUT PROTECTION (Amount: {amount})"
        super().__init__(reason, code=403, transaction_id=transaction_id)
        self.amount = amount


class InvalidTransactionTypeException(FraudDetectedException):
    """
    Raised when a low-risk transaction has an invalid type.
    
    This exception handles business rule R4 from VALFRAUD.cpy:
    - Low-risk transactions must be of type 'FUND'
    """
    
    def __init__(
        self, 
        transaction_type: str,
        transaction_id: Optional[str] = None
    ):
        """
        Initialize the invalid transaction type exception.
        
        Args:
            transaction_type: The invalid transaction type that was provided
            transaction_id: Optional transaction identifier
            
        Example:
            >>> raise InvalidTransactionTypeException(
            ...     transaction_type="WDRL",
            ...     transaction_id="TRX-12345"
            ... )
        """
        reason = f"INVALID TRANSACTION TYPE (Type: {transaction_type}, Expected: FUND)"
        super().__init__(reason, code=403, transaction_id=transaction_id)
        self.transaction_type = transaction_type


class InvalidAmountException(FraudValidationException):
    """
    Raised when a transaction amount is invalid.
    
    This exception handles validation errors for transaction amounts,
    such as negative amounts or amounts that exceed system limits.
    """
    
    def __init__(self, amount: str, reason: str):
        """
        Initialize the invalid amount exception.
        
        Args:
            amount: The invalid amount value
            reason: Specific reason why the amount is invalid
            
        Example:
            >>> raise InvalidAmountException(
            ...     amount="-100.00",
            ...     reason="Amount cannot be negative"
            ... )
        """
        message = f"Invalid transaction amount '{amount}': {reason}"
        super().__init__(message, code=400)
        self.amount = amount

# Made with Bob
