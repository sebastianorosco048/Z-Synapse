"""
Transaction Entity

This module defines the Transaction entity for the fraud validation system.
Maps to WS-TRANSACTION-MSG from TRX001.cbl in the legacy COBOL system.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional

from ..value_objects.transaction_type import TransactionType
from ..exceptions.fraud_exceptions import InvalidAmountException


@dataclass(frozen=True)
class Transaction:
    """
    Represents a financial transaction in the system.
    
    This is an immutable entity that represents a transaction.
    Maps to WS-TRANSACTION-MSG from TRX001.cbl with the following field mappings:
    - transaction_id -> WS-TRX-ID
    - origin_account -> WS-ORIGIN-ACCOUNT
    - destination_account -> WS-DEST-ACCOUNT
    - amount -> WS-AMOUNT
    - transaction_type -> WS-TRX-TYPE
    - timestamp -> WS-TRX-TIMESTAMP
    
    The entity is frozen (immutable) to prevent accidental state mutations
    and to enable functional programming patterns.
    
    Attributes:
        transaction_id: Unique identifier for the transaction
        origin_account: Account number from which funds are transferred
        destination_account: Account number to which funds are transferred
        amount: Transaction amount (must be positive)
        transaction_type: Type of transaction (FUND, WITHDRAWAL, DEPOSIT)
        timestamp: When the transaction was initiated
        description: Optional transaction description
        reference: Optional external reference number
    """
    
    transaction_id: str
    origin_account: str
    destination_account: str
    amount: Decimal
    transaction_type: TransactionType
    timestamp: datetime
    description: Optional[str] = None
    reference: Optional[str] = None
    
    def __post_init__(self) -> None:
        """
        Validate transaction data after initialization.
        
        Raises:
            ValueError: If any required field is invalid
            InvalidAmountException: If amount is invalid
        """
        # Validate transaction ID
        if not self.transaction_id or not self.transaction_id.strip():
            raise ValueError("Transaction ID cannot be empty")
        
        # Validate account numbers
        if not self.origin_account or not self.origin_account.strip():
            raise ValueError("Origin account cannot be empty")
        
        if not self.destination_account or not self.destination_account.strip():
            raise ValueError("Destination account cannot be empty")
        
        # Validate amount
        if self.amount <= Decimal('0'):
            raise InvalidAmountException(
                amount=str(self.amount),
                reason="Amount must be greater than zero"
            )
        
        # Validate amount precision (max 2 decimal places)
        exponent = self.amount.as_tuple().exponent
        if isinstance(exponent, int) and exponent < -2:
            raise InvalidAmountException(
                amount=str(self.amount),
                reason="Amount cannot have more than 2 decimal places"
            )
    
    def is_high_risk(self, threshold: Decimal) -> bool:
        """
        Determine if this transaction is high-risk based on amount.
        
        This method implements business rule R1 from VALFRAUD.cpy:
        - Transactions with amount > threshold are considered high-risk
        
        Args:
            threshold: The amount threshold for high-risk classification
            
        Returns:
            True if the transaction amount exceeds the threshold
            
        Example:
            >>> from decimal import Decimal
            >>> trx = Transaction(
            ...     transaction_id="TRX001",
            ...     origin_account="ACC001",
            ...     destination_account="ACC002",
            ...     amount=Decimal("6000.00"),
            ...     transaction_type=TransactionType.FUND,
            ...     timestamp=datetime.now()
            ... )
            >>> trx.is_high_risk(Decimal("5000.00"))
            True
        """
        return self.amount > threshold
    
    def is_low_risk(self, threshold: Decimal) -> bool:
        """
        Determine if this transaction is low-risk based on amount.
        
        Args:
            threshold: The amount threshold for high-risk classification
            
        Returns:
            True if the transaction amount is at or below the threshold
            
        Example:
            >>> from decimal import Decimal
            >>> trx = Transaction(
            ...     transaction_id="TRX001",
            ...     origin_account="ACC001",
            ...     destination_account="ACC002",
            ...     amount=Decimal("3000.00"),
            ...     transaction_type=TransactionType.FUND,
            ...     timestamp=datetime.now()
            ... )
            >>> trx.is_low_risk(Decimal("5000.00"))
            True
        """
        return self.amount <= threshold
    
    def has_valid_type_for_low_risk(self) -> bool:
        """
        Check if the transaction type is valid for low-risk transactions.
        
        This method implements business rule R4/R5 from VALFRAUD.cpy:
        - Only FUND transactions are allowed for low-risk amounts
        
        Returns:
            True if the transaction type is allowed for low-risk transactions
            
        Example:
            >>> trx = Transaction(
            ...     transaction_id="TRX001",
            ...     origin_account="ACC001",
            ...     destination_account="ACC002",
            ...     amount=Decimal("3000.00"),
            ...     transaction_type=TransactionType.FUND,
            ...     timestamp=datetime.now()
            ... )
            >>> trx.has_valid_type_for_low_risk()
            True
        """
        return self.transaction_type.is_allowed_for_low_risk()
    
    def to_dict(self) -> dict:
        """
        Convert the Transaction entity to a dictionary representation.
        
        Useful for serialization, logging, and API responses.
        
        Returns:
            Dictionary representation of the transaction
            
        Example:
            >>> trx = Transaction(...)
            >>> trx.to_dict()
            {'transaction_id': 'TRX001', 'amount': '3000.00', ...}
        """
        return {
            'transaction_id': self.transaction_id,
            'origin_account': self.origin_account,
            'destination_account': self.destination_account,
            'amount': str(self.amount),
            'transaction_type': self.transaction_type.value,
            'timestamp': self.timestamp.isoformat(),
            'description': self.description,
            'reference': self.reference
        }
    
    @classmethod
    def from_legacy_message(
        cls,
        transaction_id: str,
        origin_account: str,
        destination_account: str,
        amount: str,
        transaction_type: str,
        timestamp: Optional[datetime] = None,
        description: Optional[str] = None,
        reference: Optional[str] = None
    ) -> 'Transaction':
        """
        Create a Transaction instance from legacy COBOL message data.
        
        This factory method handles the conversion from COBOL data types
        to Python types, specifically converting string amounts to Decimal
        and string transaction types to TransactionType enum.
        
        Args:
            transaction_id: Transaction identifier from WS-TRX-ID
            origin_account: Origin account from WS-ORIGIN-ACCOUNT
            destination_account: Destination account from WS-DEST-ACCOUNT
            amount: Amount as string from WS-AMOUNT
            transaction_type: Transaction type code from WS-TRX-TYPE
            timestamp: Transaction timestamp (defaults to now if not provided)
            description: Optional transaction description
            reference: Optional external reference
            
        Returns:
            A new Transaction instance
            
        Raises:
            ValueError: If transaction_type is invalid
            InvalidAmountException: If amount cannot be parsed or is invalid
            
        Example:
            >>> trx = Transaction.from_legacy_message(
            ...     transaction_id="TRX001",
            ...     origin_account="ACC001",
            ...     destination_account="ACC002",
            ...     amount="3000.00",
            ...     transaction_type="FUND"
            ... )
            >>> trx.amount
            Decimal('3000.00')
        """
        # Parse amount
        try:
            parsed_amount = Decimal(amount.strip())
        except Exception as e:
            raise InvalidAmountException(
                amount=amount,
                reason=f"Cannot parse amount: {str(e)}"
            )
        
        # Parse transaction type
        parsed_type = TransactionType.from_string(transaction_type)
        
        # Use current time if timestamp not provided
        parsed_timestamp = timestamp or datetime.now()
        
        return cls(
            transaction_id=transaction_id.strip(),
            origin_account=origin_account.strip(),
            destination_account=destination_account.strip(),
            amount=parsed_amount,
            transaction_type=parsed_type,
            timestamp=parsed_timestamp,
            description=description.strip() if description else None,
            reference=reference.strip() if reference else None
        )
    
    def format_amount(self) -> str:
        """
        Format the transaction amount for display or legacy system output.
        
        Returns:
            Amount formatted with 2 decimal places
            
        Example:
            >>> trx = Transaction(amount=Decimal("3000"), ...)
            >>> trx.format_amount()
            '3000.00'
        """
        return f"{self.amount:.2f}"

# Made with Bob
