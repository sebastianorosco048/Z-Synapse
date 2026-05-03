"""
Transaction Type Value Object

This module defines valid transaction types for the fraud validation system.
Maps to transaction type codes from the legacy COBOL system.
"""

from enum import Enum


class TransactionType(Enum):
    """
    Valid transaction types in the system.
    
    This enum replaces the string-based transaction type checks from VALFRAUD.cpy
    and provides type safety for transaction type validation.
    
    Attributes:
        FUND: Fund transfer transaction (allowed for low-risk transactions)
        WITHDRAWAL: Withdrawal transaction
        DEPOSIT: Deposit transaction
    """
    
    FUND = "FUND"
    WITHDRAWAL = "WDRL"
    DEPOSIT = "DPST"
    
    @classmethod
    def from_string(cls, value: str) -> 'TransactionType':
        """
        Create a TransactionType from a string value.
        
        Args:
            value: String representation of the transaction type
            
        Returns:
            TransactionType enum member
            
        Raises:
            ValueError: If the value doesn't match any valid transaction type
            
        Example:
            >>> TransactionType.from_string("FUND")
            <TransactionType.FUND: 'FUND'>
        """
        try:
            return cls(value.upper())
        except ValueError:
            valid_types = ", ".join([t.value for t in cls])
            raise ValueError(
                f"Invalid transaction type: '{value}'. "
                f"Valid types are: {valid_types}"
            )
    
    def is_allowed_for_low_risk(self) -> bool:
        """
        Check if this transaction type is allowed for low-risk transactions.
        
        According to business rule R4/R5 from VALFRAUD.cpy:
        - Only FUND transactions are allowed for low-risk amounts
        
        Returns:
            True if this transaction type is allowed for low-risk transactions
            
        Example:
            >>> TransactionType.FUND.is_allowed_for_low_risk()
            True
            >>> TransactionType.WITHDRAWAL.is_allowed_for_low_risk()
            False
        """
        return self == TransactionType.FUND

# Made with Bob
