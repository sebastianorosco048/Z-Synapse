"""
Validate Fraud Use Case

This module implements the core fraud validation business logic.
Replaces the procedural GO TO logic from VALFRAUD.cpy with structured control flow.
"""

from typing import Optional

from ...domain.entities.client import Client
from ...domain.entities.transaction import Transaction
from ...domain.exceptions.fraud_exceptions import (
    HighRiskTransactionException,
    InvalidTransactionTypeException,
    FraudValidationException
)
from ..dtos.validation_result import ValidationResult
from ...infrastructure.config.fraud_config import FraudConfig
from ...infrastructure.logging.fraud_logger import FraudLogger


class ValidateFraudUseCase:
    """
    Use case for validating transactions against fraud detection rules.
    
    This class implements the business logic from VALFRAUD.cpy using Clean
    Architecture principles. It eliminates all GO TO statements and replaces
    them with structured control flow.
    
    Business Rules (from VALFRAUD.cpy):
    - R1: Transactions > 5000.00 are high-risk
    - R2: High-risk transactions without fraud protection are rejected (403)
    - R3: High-risk transactions with fraud protection are approved (0)
    - R4: Low-risk transactions with invalid type are rejected (403)
    - R5: Low-risk transactions with valid type (FUND) are approved (0)
    
    Control Flow Transformation:
    - 1000-CHECK-FRAUD-RULES -> execute()
    - 1100-HIGH-RISK-CHECK -> _validate_high_risk()
    - 1200-LOW-RISK-CHECK -> _validate_low_risk()
    - 1300-REJECT-TRANSACTION -> ValidationResult.rejected()
    - 1400-APPROVE-TRANSACTION -> ValidationResult.approved()
    """
    
    def __init__(
        self,
        config: Optional[FraudConfig] = None,
        logger: Optional[FraudLogger] = None
    ):
        """
        Initialize the fraud validation use case.
        
        Args:
            config: Fraud detection configuration (uses defaults if not provided)
            logger: Logger for validation operations (creates new if not provided)
        """
        self._config = config or FraudConfig()
        self._logger = logger or FraudLogger()
    
    def execute(
        self,
        transaction: Transaction,
        client: Client
    ) -> ValidationResult:
        """
        Execute fraud validation for a transaction.
        
        This is the main entry point that replaces 1000-CHECK-FRAUD-RULES
        from VALFRAUD.cpy. It orchestrates the validation logic using
        structured control flow instead of GO TO statements.
        
        Args:
            transaction: Transaction to validate
            client: Client associated with the transaction
            
        Returns:
            ValidationResult with approval/rejection decision
            
        Raises:
            FraudValidationException: If validation encounters an error
            
        Example:
            >>> from decimal import Decimal
            >>> from datetime import datetime
            >>> 
            >>> use_case = ValidateFraudUseCase()
            >>> 
            >>> transaction = Transaction(
            ...     transaction_id="TRX001",
            ...     origin_account="ACC001",
            ...     destination_account="ACC002",
            ...     amount=Decimal("3000.00"),
            ...     transaction_type=TransactionType.FUND,
            ...     timestamp=datetime.now()
            ... )
            >>> 
            >>> client = Client(
            ...     client_id="C001",
            ...     name="John Doe",
            ...     is_fraud_protected=False
            ... )
            >>> 
            >>> result = use_case.execute(transaction, client)
            >>> result.is_approved
            True
        """
        try:
            # Log validation start
            self._logger.log_validation_start(transaction, client)
            
            # Validate amount is within system limits
            if not self._config.is_amount_within_limits(transaction.amount):
                return ValidationResult.rejected(
                    reason=f"AMOUNT OUT OF BOUNDS (Min: {self._config.min_transaction_amount}, "
                           f"Max: {self._config.max_transaction_amount})",
                    response_code=400
                )
            
            # Main decision tree - replaces GO TO logic
            if transaction.is_high_risk(self._config.high_risk_threshold):
                # High-risk path (replaces GO TO 1100-HIGH-RISK-CHECK)
                result = self._validate_high_risk(transaction, client)
            else:
                # Low-risk path (replaces GO TO 1200-LOW-RISK-CHECK)
                result = self._validate_low_risk(transaction, client)
            
            # Log final result
            self._logger.log_validation_result(result, transaction, client)
            
            return result
            
        except FraudValidationException as e:
            # Log and re-raise fraud exceptions
            self._logger.log_error(e, transaction, client)
            raise
        except Exception as e:
            # Log unexpected errors and return error result
            self._logger.log_error(e, transaction, client)
            return ValidationResult.error(
                message=f"Validation error: {str(e)}",
                response_code=500
            )
    
    def _validate_high_risk(
        self,
        transaction: Transaction,
        client: Client
    ) -> ValidationResult:
        """
        Validate a high-risk transaction.
        
        This method replaces 1100-HIGH-RISK-CHECK from VALFRAUD.cpy.
        Implements business rules R2 and R3.
        
        Business Logic:
        - IF client has fraud protection -> APPROVE (R3)
        - ELSE -> REJECT and enable protection (R2)
        
        Args:
            transaction: High-risk transaction to validate
            client: Client associated with the transaction
            
        Returns:
            ValidationResult with approval/rejection decision
        """
        self._logger.log_high_risk_check(
            transaction,
            str(self._config.high_risk_threshold)
        )
        
        # Business Rule R2: High-risk without protection -> REJECT
        if not client.is_fraud_protected:
            self._logger.log_rejection(
                transaction,
                client,
                "HIGH AMOUNT WITHOUT PROTECTION"
            )
            
            # Auto-enable fraud protection if configured
            updated_client = None
            if self._config.enable_fraud_protection_on_rejection:
                updated_client = client.enable_fraud_protection()
                self._logger.log_fraud_protection_enabled(updated_client, transaction)
            
            return ValidationResult.rejected(
                reason="HIGH AMOUNT WITHOUT PROTECTION",
                message=f"Transaction amount {transaction.format_amount()} exceeds "
                       f"high-risk threshold {self._config.high_risk_threshold}. "
                       f"Fraud protection required.",
                response_code=403,
                updated_client=updated_client,
                metadata={
                    'amount': str(transaction.amount),
                    'threshold': str(self._config.high_risk_threshold),
                    'risk_level': 'HIGH'
                }
            )
        
        # Business Rule R3: High-risk with protection -> APPROVE
        self._logger.log_approval(
            transaction,
            client,
            "HIGH-RISK TRANSACTION WITH PROTECTION"
        )
        
        return ValidationResult.approved(
            message=f"High-risk transaction approved for protected client",
            metadata={
                'amount': str(transaction.amount),
                'threshold': str(self._config.high_risk_threshold),
                'risk_level': 'HIGH',
                'fraud_protected': True
            }
        )
    
    def _validate_low_risk(
        self,
        transaction: Transaction,
        client: Client
    ) -> ValidationResult:
        """
        Validate a low-risk transaction.
        
        This method replaces 1200-LOW-RISK-CHECK from VALFRAUD.cpy.
        Implements business rules R4 and R5.
        
        Business Logic:
        - IF transaction type is NOT 'FUND' -> REJECT (R4)
        - ELSE -> APPROVE (R5)
        
        Args:
            transaction: Low-risk transaction to validate
            client: Client associated with the transaction
            
        Returns:
            ValidationResult with approval/rejection decision
        """
        self._logger.log_low_risk_check(transaction)
        
        # Business Rule R4: Low-risk with invalid type -> REJECT
        if not transaction.has_valid_type_for_low_risk():
            self._logger.log_rejection(
                transaction,
                client,
                "INVALID TRANSACTION TYPE"
            )
            
            return ValidationResult.rejected(
                reason="INVALID TRANSACTION TYPE",
                message=f"Transaction type '{transaction.transaction_type.value}' "
                       f"not allowed for low-risk amounts. Only FUND transactions permitted.",
                response_code=403,
                metadata={
                    'amount': str(transaction.amount),
                    'transaction_type': transaction.transaction_type.value,
                    'allowed_types': [t.value for t in self._config.allowed_low_risk_types],
                    'risk_level': 'LOW'
                }
            )
        
        # Business Rule R5: Low-risk with valid type -> APPROVE
        self._logger.log_approval(
            transaction,
            client,
            "LOW-RISK FUND TRANSACTION"
        )
        
        return ValidationResult.approved(
            message=f"Low-risk FUND transaction approved",
            metadata={
                'amount': str(transaction.amount),
                'transaction_type': transaction.transaction_type.value,
                'risk_level': 'LOW'
            }
        )
    
    def validate_batch(
        self,
        transactions: list[tuple[Transaction, Client]]
    ) -> list[ValidationResult]:
        """
        Validate multiple transactions in batch.
        
        This method provides batch validation capability, which wasn't
        available in the legacy COBOL system.
        
        Args:
            transactions: List of (transaction, client) tuples to validate
            
        Returns:
            List of ValidationResult objects, one per transaction
            
        Example:
            >>> use_case = ValidateFraudUseCase()
            >>> transactions = [
            ...     (transaction1, client1),
            ...     (transaction2, client2)
            ... ]
            >>> results = use_case.validate_batch(transactions)
            >>> all(r.is_approved for r in results)
            False
        """
        results = []
        
        for transaction, client in transactions:
            try:
                result = self.execute(transaction, client)
                results.append(result)
            except Exception as e:
                # Continue processing other transactions even if one fails
                self._logger.log_error(e, transaction, client)
                results.append(
                    ValidationResult.error(
                        message=f"Batch validation error: {str(e)}",
                        response_code=500
                    )
                )
        
        return results
    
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
        self._logger.info(
            "Fraud detection configuration updated",
            high_risk_threshold=str(config.high_risk_threshold)
        )

# Made with Bob
