"""
Fraud Configuration

This module defines configuration for fraud detection business rules.
Replaces magic numbers from VALFRAUD.cpy with configurable parameters.
"""

from dataclasses import dataclass
from decimal import Decimal
from typing import FrozenSet

from ...domain.value_objects.transaction_type import TransactionType


@dataclass(frozen=True)
class FraudConfig:
    """
    Configuration for fraud detection business rules.
    
    This configuration class externalizes the business rule thresholds
    and parameters that were hardcoded in VALFRAUD.cpy, making them
    configurable and testable.
    
    Key business rules from VALFRAUD.cpy:
    - R1: Transactions > 5000.00 are high-risk
    - R4/R5: Only FUND transactions allowed for low-risk amounts
    
    Attributes:
        high_risk_threshold: Amount threshold for high-risk classification (default: 5000.00)
        allowed_low_risk_types: Transaction types allowed for low-risk amounts
        enable_fraud_protection_on_rejection: Auto-enable protection when high-risk rejected
        max_transaction_amount: Maximum allowed transaction amount
        min_transaction_amount: Minimum allowed transaction amount
    """
    
    high_risk_threshold: Decimal = Decimal("5000.00")
    allowed_low_risk_types: FrozenSet[TransactionType] = frozenset([TransactionType.FUND])
    enable_fraud_protection_on_rejection: bool = True
    max_transaction_amount: Decimal = Decimal("999999.99")
    min_transaction_amount: Decimal = Decimal("0.01")
    
    def __post_init__(self) -> None:
        """
        Validate configuration after initialization.
        
        Raises:
            ValueError: If configuration values are invalid
        """
        # Validate threshold is positive
        if self.high_risk_threshold <= Decimal('0'):
            raise ValueError(
                f"High risk threshold must be positive, got {self.high_risk_threshold}"
            )
        
        # Validate max > min
        if self.max_transaction_amount <= self.min_transaction_amount:
            raise ValueError(
                f"Max transaction amount ({self.max_transaction_amount}) must be "
                f"greater than min ({self.min_transaction_amount})"
            )
        
        # Validate threshold is within bounds
        if self.high_risk_threshold > self.max_transaction_amount:
            raise ValueError(
                f"High risk threshold ({self.high_risk_threshold}) cannot exceed "
                f"max transaction amount ({self.max_transaction_amount})"
            )
        
        # Validate at least one transaction type is allowed
        if not self.allowed_low_risk_types:
            raise ValueError("At least one transaction type must be allowed for low-risk")
    
    def is_high_risk_amount(self, amount: Decimal) -> bool:
        """
        Check if an amount is considered high-risk.
        
        Implements business rule R1 from VALFRAUD.cpy.
        
        Args:
            amount: Transaction amount to check
            
        Returns:
            True if amount exceeds the high-risk threshold
            
        Example:
            >>> config = FraudConfig()
            >>> config.is_high_risk_amount(Decimal("6000.00"))
            True
            >>> config.is_high_risk_amount(Decimal("3000.00"))
            False
        """
        return amount > self.high_risk_threshold
    
    def is_low_risk_amount(self, amount: Decimal) -> bool:
        """
        Check if an amount is considered low-risk.
        
        Args:
            amount: Transaction amount to check
            
        Returns:
            True if amount is at or below the high-risk threshold
            
        Example:
            >>> config = FraudConfig()
            >>> config.is_low_risk_amount(Decimal("3000.00"))
            True
        """
        return amount <= self.high_risk_threshold
    
    def is_allowed_low_risk_type(self, transaction_type: TransactionType) -> bool:
        """
        Check if a transaction type is allowed for low-risk amounts.
        
        Implements business rule R4/R5 from VALFRAUD.cpy.
        
        Args:
            transaction_type: Transaction type to check
            
        Returns:
            True if the transaction type is allowed for low-risk amounts
            
        Example:
            >>> config = FraudConfig()
            >>> config.is_allowed_low_risk_type(TransactionType.FUND)
            True
            >>> config.is_allowed_low_risk_type(TransactionType.WITHDRAWAL)
            False
        """
        return transaction_type in self.allowed_low_risk_types
    
    def is_amount_within_limits(self, amount: Decimal) -> bool:
        """
        Check if an amount is within the configured limits.
        
        Args:
            amount: Transaction amount to check
            
        Returns:
            True if amount is within min and max limits
            
        Example:
            >>> config = FraudConfig()
            >>> config.is_amount_within_limits(Decimal("5000.00"))
            True
            >>> config.is_amount_within_limits(Decimal("0.00"))
            False
        """
        return self.min_transaction_amount <= amount <= self.max_transaction_amount
    
    def get_risk_level(self, amount: Decimal) -> str:
        """
        Get the risk level classification for an amount.
        
        Args:
            amount: Transaction amount to classify
            
        Returns:
            Risk level as string: "HIGH", "LOW", or "OUT_OF_BOUNDS"
            
        Example:
            >>> config = FraudConfig()
            >>> config.get_risk_level(Decimal("6000.00"))
            'HIGH'
            >>> config.get_risk_level(Decimal("3000.00"))
            'LOW'
        """
        if not self.is_amount_within_limits(amount):
            return "OUT_OF_BOUNDS"
        
        if self.is_high_risk_amount(amount):
            return "HIGH"
        
        return "LOW"
    
    @classmethod
    def from_dict(cls, config_dict: dict) -> 'FraudConfig':
        """
        Create a FraudConfig from a dictionary.
        
        Useful for loading configuration from JSON, YAML, or environment variables.
        
        Args:
            config_dict: Dictionary with configuration values
            
        Returns:
            FraudConfig instance
            
        Example:
            >>> config = FraudConfig.from_dict({
            ...     'high_risk_threshold': '5000.00',
            ...     'enable_fraud_protection_on_rejection': True
            ... })
            >>> config.high_risk_threshold
            Decimal('5000.00')
        """
        # Parse high_risk_threshold
        high_risk_threshold = Decimal(
            str(config_dict.get('high_risk_threshold', '5000.00'))
        )
        
        # Parse allowed_low_risk_types
        allowed_types_raw = config_dict.get('allowed_low_risk_types', ['FUND'])
        allowed_types = frozenset(
            TransactionType.from_string(t) for t in allowed_types_raw
        )
        
        # Parse boolean flag
        enable_protection = config_dict.get(
            'enable_fraud_protection_on_rejection', 
            True
        )
        
        # Parse max/min amounts
        max_amount = Decimal(
            str(config_dict.get('max_transaction_amount', '999999.99'))
        )
        min_amount = Decimal(
            str(config_dict.get('min_transaction_amount', '0.01'))
        )
        
        return cls(
            high_risk_threshold=high_risk_threshold,
            allowed_low_risk_types=allowed_types,
            enable_fraud_protection_on_rejection=enable_protection,
            max_transaction_amount=max_amount,
            min_transaction_amount=min_amount
        )
    
    def to_dict(self) -> dict:
        """
        Convert the FraudConfig to a dictionary representation.
        
        Returns:
            Dictionary representation of the configuration
            
        Example:
            >>> config = FraudConfig()
            >>> config.to_dict()
            {'high_risk_threshold': '5000.00', ...}
        """
        return {
            'high_risk_threshold': str(self.high_risk_threshold),
            'allowed_low_risk_types': [t.value for t in self.allowed_low_risk_types],
            'enable_fraud_protection_on_rejection': self.enable_fraud_protection_on_rejection,
            'max_transaction_amount': str(self.max_transaction_amount),
            'min_transaction_amount': str(self.min_transaction_amount)
        }
    
    @classmethod
    def development(cls) -> 'FraudConfig':
        """
        Create a development configuration with relaxed thresholds.
        
        Returns:
            FraudConfig with development settings
        """
        return cls(
            high_risk_threshold=Decimal("1000.00"),
            max_transaction_amount=Decimal("10000.00")
        )
    
    @classmethod
    def production(cls) -> 'FraudConfig':
        """
        Create a production configuration with standard thresholds.
        
        Returns:
            FraudConfig with production settings
        """
        return cls(
            high_risk_threshold=Decimal("5000.00"),
            max_transaction_amount=Decimal("999999.99")
        )
    
    @classmethod
    def strict(cls) -> 'FraudConfig':
        """
        Create a strict configuration with conservative thresholds.
        
        Returns:
            FraudConfig with strict settings
        """
        return cls(
            high_risk_threshold=Decimal("2000.00"),
            max_transaction_amount=Decimal("50000.00")
        )

# Made with Bob
