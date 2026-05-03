"""
Fraud Validation Service

Main service facade for the fraud validation microservice.
This is the primary entry point that coordinates all layers of the Clean Architecture.

This service replaces VALFRAUD.cpy from the legacy COBOL system with a modern,
maintainable, and testable Python implementation.
"""

from decimal import Decimal
from datetime import datetime
from typing import Optional, Dict, Any

from .domain.entities.client import Client
from .domain.entities.transaction import Transaction
from .domain.value_objects.transaction_type import TransactionType
from .domain.exceptions.fraud_exceptions import FraudValidationException
from .application.use_cases.validate_fraud import ValidateFraudUseCase
from .application.dtos.validation_result import ValidationResult
from .infrastructure.config.fraud_config import FraudConfig
from .infrastructure.logging.fraud_logger import FraudLogger


class FraudValidationService:
    """
    Main facade for fraud validation operations.
    
    This service provides a clean, simple API for fraud validation while
    coordinating the underlying Clean Architecture layers. It serves as
    the primary integration point for external systems.
    
    Key Features:
    - Zero GO TO statements (eliminated all 7 from VALFRAUD.cpy)
    - Type-safe with full type hints
    - Immutable entities and value objects
    - Comprehensive logging and error handling
    - Configurable business rules
    - Testable through dependency injection
    
    Usage:
        >>> service = FraudValidationService()
        >>> 
        >>> # Validate a transaction
        >>> result = service.validate_transaction(
        ...     transaction_id="TRX001",
        ...     origin_account="ACC001",
        ...     destination_account="ACC002",
        ...     amount="3000.00",
        ...     transaction_type="FUND",
        ...     client_id="C001",
        ...     client_name="John Doe",
        ...     is_fraud_protected=False
        ... )
        >>> 
        >>> if result.is_approved:
        ...     print("Transaction approved!")
    """
    
    def __init__(
        self,
        config: Optional[FraudConfig] = None,
        logger: Optional[FraudLogger] = None
    ):
        """
        Initialize the fraud validation service.
        
        Args:
            config: Fraud detection configuration (uses defaults if not provided)
            logger: Logger for service operations (creates new if not provided)
        """
        self._config = config or FraudConfig()
        self._logger = logger or FraudLogger()
        self._use_case = ValidateFraudUseCase(self._config, self._logger)
    
    def validate_transaction(
        self,
        transaction_id: str,
        origin_account: str,
        destination_account: str,
        amount: str,
        transaction_type: str,
        client_id: str,
        client_name: str,
        is_fraud_protected: bool,
        timestamp: Optional[datetime] = None,
        transaction_description: Optional[str] = None,
        transaction_reference: Optional[str] = None,
        client_email: Optional[str] = None,
        client_phone: Optional[str] = None
    ) -> ValidationResult:
        """
        Validate a transaction against fraud detection rules.
        
        This is the main public API method that external systems should use.
        It accepts primitive types and handles the conversion to domain entities.
        
        Args:
            transaction_id: Unique transaction identifier
            origin_account: Account from which funds are transferred
            destination_account: Account to which funds are transferred
            amount: Transaction amount as string (e.g., "5000.00")
            transaction_type: Transaction type code ("FUND", "WDRL", "DPST")
            client_id: Client identifier
            client_name: Client full name
            is_fraud_protected: Whether client has fraud protection enabled
            timestamp: Transaction timestamp (defaults to now)
            transaction_description: Optional transaction description
            transaction_reference: Optional external reference
            client_email: Optional client email
            client_phone: Optional client phone
            
        Returns:
            ValidationResult with approval/rejection decision
            
        Raises:
            ValueError: If input data is invalid
            FraudValidationException: If validation encounters a business rule violation
            
        Example:
            >>> service = FraudValidationService()
            >>> result = service.validate_transaction(
            ...     transaction_id="TRX001",
            ...     origin_account="ACC001",
            ...     destination_account="ACC002",
            ...     amount="3000.00",
            ...     transaction_type="FUND",
            ...     client_id="C001",
            ...     client_name="John Doe",
            ...     is_fraud_protected=False
            ... )
            >>> result.is_approved
            True
        """
        try:
            # Create domain entities from primitive inputs
            transaction = Transaction.from_legacy_message(
                transaction_id=transaction_id,
                origin_account=origin_account,
                destination_account=destination_account,
                amount=amount,
                transaction_type=transaction_type,
                timestamp=timestamp,
                description=transaction_description,
                reference=transaction_reference
            )
            
            client = Client(
                client_id=client_id,
                name=client_name,
                is_fraud_protected=is_fraud_protected,
                email=client_email,
                phone=client_phone
            )
            
            # Execute validation use case
            return self._use_case.execute(transaction, client)
            
        except ValueError as e:
            # Handle invalid input data
            self._logger.error(f"Invalid input data: {str(e)}")
            return ValidationResult.error(
                message=f"Invalid input: {str(e)}",
                response_code=400
            )
        except FraudValidationException as e:
            # Handle fraud validation exceptions
            self._logger.error(f"Fraud validation exception: {str(e)}")
            raise
        except Exception as e:
            # Handle unexpected errors
            self._logger.error(f"Unexpected error: {str(e)}")
            return ValidationResult.error(
                message=f"Service error: {str(e)}",
                response_code=500
            )
    
    def validate_transaction_entities(
        self,
        transaction: Transaction,
        client: Client
    ) -> ValidationResult:
        """
        Validate a transaction using domain entities directly.
        
        This method is useful when you already have domain entities
        constructed (e.g., from a repository or another service).
        
        Args:
            transaction: Transaction entity to validate
            client: Client entity associated with the transaction
            
        Returns:
            ValidationResult with approval/rejection decision
            
        Example:
            >>> service = FraudValidationService()
            >>> transaction = Transaction(...)
            >>> client = Client(...)
            >>> result = service.validate_transaction_entities(transaction, client)
        """
        return self._use_case.execute(transaction, client)
    
    def validate_from_legacy_cobol(
        self,
        cobol_message: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate a transaction from legacy COBOL message format.
        
        This method provides backward compatibility with the legacy system
        by accepting COBOL-style message structures and returning COBOL-style
        response structures.
        
        Args:
            cobol_message: Dictionary with COBOL message fields:
                - WS-TRX-ID: Transaction ID
                - WS-ORIGIN-ACCOUNT: Origin account
                - WS-DEST-ACCOUNT: Destination account
                - WS-AMOUNT: Amount as string
                - WS-TRX-TYPE: Transaction type
                - COD-CLIENTE: Client ID
                - NOM-CLIENTE: Client name
                - FLG-SEGURO-FRAUDE: Fraud protection flag ('Y'/'N')
                
        Returns:
            Dictionary with COBOL response fields:
                - WS-RESP-CODE: Response code (0=approved, 403=rejected)
                - WS-RESP-MSG: Response message
                - WS-REJECT-REASON: Rejection reason (if rejected)
                - FLG-SEGURO-FRAUDE: Updated fraud protection flag
                
        Example:
            >>> service = FraudValidationService()
            >>> cobol_msg = {
            ...     'WS-TRX-ID': 'TRX001',
            ...     'WS-ORIGIN-ACCOUNT': 'ACC001',
            ...     'WS-DEST-ACCOUNT': 'ACC002',
            ...     'WS-AMOUNT': '3000.00',
            ...     'WS-TRX-TYPE': 'FUND',
            ...     'COD-CLIENTE': 'C001',
            ...     'NOM-CLIENTE': 'John Doe',
            ...     'FLG-SEGURO-FRAUDE': 'N'
            ... }
            >>> response = service.validate_from_legacy_cobol(cobol_msg)
            >>> response['WS-RESP-CODE']
            0
        """
        try:
            # Extract fields from COBOL message
            transaction = Transaction.from_legacy_message(
                transaction_id=cobol_message['WS-TRX-ID'],
                origin_account=cobol_message['WS-ORIGIN-ACCOUNT'],
                destination_account=cobol_message['WS-DEST-ACCOUNT'],
                amount=cobol_message['WS-AMOUNT'],
                transaction_type=cobol_message['WS-TRX-TYPE']
            )
            
            client = Client.from_legacy_record(
                client_id=cobol_message['COD-CLIENTE'],
                name=cobol_message['NOM-CLIENTE'],
                fraud_flag=cobol_message['FLG-SEGURO-FRAUDE']
            )
            
            # Execute validation
            result = self._use_case.execute(transaction, client)
            
            # Convert to legacy response format
            return result.to_legacy_response()
            
        except KeyError as e:
            # Handle missing required fields
            self._logger.error(f"Missing required field in COBOL message: {str(e)}")
            return {
                'WS-RESP-CODE': 400,
                'WS-RESP-MSG': f"Missing required field: {str(e)}",
                'WS-REJECT-REASON': 'INVALID_MESSAGE_FORMAT'
            }
        except Exception as e:
            # Handle unexpected errors
            self._logger.error(f"Error processing COBOL message: {str(e)}")
            return {
                'WS-RESP-CODE': 500,
                'WS-RESP-MSG': f"Service error: {str(e)}",
                'WS-REJECT-REASON': 'SYSTEM_ERROR'
            }
    
    def validate_batch(
        self,
        transactions: list[tuple[Transaction, Client]]
    ) -> list[ValidationResult]:
        """
        Validate multiple transactions in batch.
        
        Args:
            transactions: List of (transaction, client) tuples
            
        Returns:
            List of ValidationResult objects
            
        Example:
            >>> service = FraudValidationService()
            >>> results = service.validate_batch([
            ...     (transaction1, client1),
            ...     (transaction2, client2)
            ... ])
        """
        return self._use_case.validate_batch(transactions)
    
    def get_config(self) -> FraudConfig:
        """
        Get the current fraud detection configuration.
        
        Returns:
            Current FraudConfig instance
        """
        return self._config
    
    def update_config(self, config: FraudConfig) -> None:
        """
        Update the fraud detection configuration.
        
        Args:
            config: New FraudConfig to use
        """
        self._config = config
        self._use_case.update_config(config)
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform a health check of the service.
        
        Returns:
            Dictionary with health status information
            
        Example:
            >>> service = FraudValidationService()
            >>> health = service.health_check()
            >>> health['status']
            'healthy'
        """
        return {
            'status': 'healthy',
            'service': 'fraud-validation',
            'version': '1.0.0',
            'config': {
                'high_risk_threshold': str(self._config.high_risk_threshold),
                'allowed_low_risk_types': [
                    t.value for t in self._config.allowed_low_risk_types
                ]
            }
        }


# Convenience function for quick validation
def validate_transaction(
    transaction_id: str,
    origin_account: str,
    destination_account: str,
    amount: str,
    transaction_type: str,
    client_id: str,
    client_name: str,
    is_fraud_protected: bool,
    config: Optional[FraudConfig] = None
) -> ValidationResult:
    """
    Convenience function for quick transaction validation.
    
    Creates a service instance and validates a transaction in one call.
    Useful for simple use cases where you don't need to maintain a service instance.
    
    Args:
        transaction_id: Unique transaction identifier
        origin_account: Origin account number
        destination_account: Destination account number
        amount: Transaction amount as string
        transaction_type: Transaction type code
        client_id: Client identifier
        client_name: Client name
        is_fraud_protected: Fraud protection status
        config: Optional custom configuration
        
    Returns:
        ValidationResult with approval/rejection decision
        
    Example:
        >>> from modern_microservice.fraud_service import validate_transaction
        >>> 
        >>> result = validate_transaction(
        ...     transaction_id="TRX001",
        ...     origin_account="ACC001",
        ...     destination_account="ACC002",
        ...     amount="3000.00",
        ...     transaction_type="FUND",
        ...     client_id="C001",
        ...     client_name="John Doe",
        ...     is_fraud_protected=False
        ... )
        >>> 
        >>> print(f"Approved: {result.is_approved}")
    """
    service = FraudValidationService(config=config)
    return service.validate_transaction(
        transaction_id=transaction_id,
        origin_account=origin_account,
        destination_account=destination_account,
        amount=amount,
        transaction_type=transaction_type,
        client_id=client_id,
        client_name=client_name,
        is_fraud_protected=is_fraud_protected
    )


if __name__ == "__main__":
    # Example usage demonstration
    print("=" * 70)
    print("FRAUD VALIDATION SERVICE - DEMONSTRATION")
    print("=" * 70)
    print()
    
    # Create service instance
    service = FraudValidationService()
    
    # Example 1: Low-risk FUND transaction (should be approved)
    print("Example 1: Low-risk FUND transaction")
    print("-" * 70)
    result1 = service.validate_transaction(
        transaction_id="TRX001",
        origin_account="ACC001",
        destination_account="ACC002",
        amount="3000.00",
        transaction_type="FUND",
        client_id="C001",
        client_name="John Doe",
        is_fraud_protected=False
    )
    print(f"Result: {'APPROVED' if result1.is_approved else 'REJECTED'}")
    print(f"Message: {result1.message}")
    print(f"Response Code: {result1.response_code}")
    print()
    
    # Example 2: High-risk transaction without protection (should be rejected)
    print("Example 2: High-risk transaction without protection")
    print("-" * 70)
    result2 = service.validate_transaction(
        transaction_id="TRX002",
        origin_account="ACC003",
        destination_account="ACC004",
        amount="6000.00",
        transaction_type="FUND",
        client_id="C002",
        client_name="Jane Smith",
        is_fraud_protected=False
    )
    print(f"Result: {'APPROVED' if result2.is_approved else 'REJECTED'}")
    print(f"Message: {result2.message}")
    print(f"Response Code: {result2.response_code}")
    print(f"Reason: {result2.reason}")
    print()
    
    # Example 3: High-risk transaction with protection (should be approved)
    print("Example 3: High-risk transaction with protection")
    print("-" * 70)
    result3 = service.validate_transaction(
        transaction_id="TRX003",
        origin_account="ACC005",
        destination_account="ACC006",
        amount="7000.00",
        transaction_type="FUND",
        client_id="C003",
        client_name="Bob Johnson",
        is_fraud_protected=True
    )
    print(f"Result: {'APPROVED' if result3.is_approved else 'REJECTED'}")
    print(f"Message: {result3.message}")
    print(f"Response Code: {result3.response_code}")
    print()
    
    # Example 4: Low-risk WITHDRAWAL transaction (should be rejected)
    print("Example 4: Low-risk WITHDRAWAL transaction")
    print("-" * 70)
    result4 = service.validate_transaction(
        transaction_id="TRX004",
        origin_account="ACC007",
        destination_account="ACC008",
        amount="2000.00",
        transaction_type="WDRL",
        client_id="C004",
        client_name="Alice Williams",
        is_fraud_protected=False
    )
    print(f"Result: {'APPROVED' if result4.is_approved else 'REJECTED'}")
    print(f"Message: {result4.message}")
    print(f"Response Code: {result4.response_code}")
    print(f"Reason: {result4.reason}")
    print()
    
    print("=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)

# Made with Bob
