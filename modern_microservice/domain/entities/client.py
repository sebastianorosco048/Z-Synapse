"""
Client Entity

This module defines the Client entity for the fraud validation system.
Maps to CLIENT-RECORD from CLIENTE.cpy in the legacy COBOL system.
"""

from dataclasses import dataclass, replace
from typing import Optional


@dataclass(frozen=True)
class Client:
    """
    Represents a client with fraud protection status.
    
    This is an immutable entity that represents a client in the system.
    Maps to CLIENT-RECORD from CLIENTE.cpy with the following field mappings:
    - client_id -> COD-CLIENTE
    - name -> NOM-CLIENTE
    - is_fraud_protected -> FLG-SEGURO-FRAUDE ('Y'/'N')
    
    The entity is frozen (immutable) to prevent accidental state mutations
    and to enable functional programming patterns.
    
    Attributes:
        client_id: Unique identifier for the client
        name: Client's full name
        is_fraud_protected: Whether the client has fraud protection enabled
        email: Optional client email for notifications
        phone: Optional client phone number
    """
    
    client_id: str
    name: str
    is_fraud_protected: bool
    email: Optional[str] = None
    phone: Optional[str] = None
    
    def __post_init__(self) -> None:
        """
        Validate client data after initialization.
        
        Raises:
            ValueError: If client_id or name is empty
        """
        if not self.client_id or not self.client_id.strip():
            raise ValueError("Client ID cannot be empty")
        
        if not self.name or not self.name.strip():
            raise ValueError("Client name cannot be empty")
    
    def enable_fraud_protection(self) -> 'Client':
        """
        Create a new Client instance with fraud protection enabled.
        
        This method follows the immutable update pattern, returning a new
        Client instance rather than modifying the existing one.
        
        Returns:
            A new Client instance with is_fraud_protected set to True
            
        Example:
            >>> client = Client(client_id="C001", name="John Doe", is_fraud_protected=False)
            >>> protected_client = client.enable_fraud_protection()
            >>> protected_client.is_fraud_protected
            True
            >>> client.is_fraud_protected  # Original unchanged
            False
        """
        return replace(self, is_fraud_protected=True)
    
    def disable_fraud_protection(self) -> 'Client':
        """
        Create a new Client instance with fraud protection disabled.
        
        This method follows the immutable update pattern, returning a new
        Client instance rather than modifying the existing one.
        
        Returns:
            A new Client instance with is_fraud_protected set to False
            
        Example:
            >>> client = Client(client_id="C001", name="John Doe", is_fraud_protected=True)
            >>> unprotected_client = client.disable_fraud_protection()
            >>> unprotected_client.is_fraud_protected
            False
        """
        return replace(self, is_fraud_protected=False)
    
    def update_contact_info(
        self, 
        email: Optional[str] = None, 
        phone: Optional[str] = None
    ) -> 'Client':
        """
        Create a new Client instance with updated contact information.
        
        Args:
            email: New email address (None to keep current)
            phone: New phone number (None to keep current)
            
        Returns:
            A new Client instance with updated contact information
            
        Example:
            >>> client = Client(client_id="C001", name="John Doe", is_fraud_protected=True)
            >>> updated = client.update_contact_info(email="john@example.com")
            >>> updated.email
            'john@example.com'
        """
        updates = {}
        if email is not None:
            updates['email'] = email
        if phone is not None:
            updates['phone'] = phone
        
        return replace(self, **updates)
    
    def to_dict(self) -> dict:
        """
        Convert the Client entity to a dictionary representation.
        
        Useful for serialization, logging, and API responses.
        
        Returns:
            Dictionary representation of the client
            
        Example:
            >>> client = Client(client_id="C001", name="John Doe", is_fraud_protected=True)
            >>> client.to_dict()
            {'client_id': 'C001', 'name': 'John Doe', 'is_fraud_protected': True, ...}
        """
        return {
            'client_id': self.client_id,
            'name': self.name,
            'is_fraud_protected': self.is_fraud_protected,
            'email': self.email,
            'phone': self.phone
        }
    
    @classmethod
    def from_legacy_record(
        cls,
        client_id: str,
        name: str,
        fraud_flag: str,
        email: Optional[str] = None,
        phone: Optional[str] = None
    ) -> 'Client':
        """
        Create a Client instance from legacy COBOL record data.
        
        This factory method handles the conversion from COBOL data types
        to Python types, specifically converting the 'Y'/'N' flag to boolean.
        
        Args:
            client_id: Client identifier from COD-CLIENTE
            name: Client name from NOM-CLIENTE
            fraud_flag: Fraud protection flag from FLG-SEGURO-FRAUDE ('Y' or 'N')
            email: Optional email address
            phone: Optional phone number
            
        Returns:
            A new Client instance
            
        Raises:
            ValueError: If fraud_flag is not 'Y' or 'N'
            
        Example:
            >>> client = Client.from_legacy_record(
            ...     client_id="C001",
            ...     name="John Doe",
            ...     fraud_flag="Y"
            ... )
            >>> client.is_fraud_protected
            True
        """
        fraud_flag_upper = fraud_flag.upper().strip()
        
        if fraud_flag_upper not in ('Y', 'N'):
            raise ValueError(
                f"Invalid fraud protection flag: '{fraud_flag}'. "
                f"Expected 'Y' or 'N'"
            )
        
        is_fraud_protected = fraud_flag_upper == 'Y'
        
        return cls(
            client_id=client_id.strip(),
            name=name.strip(),
            is_fraud_protected=is_fraud_protected,
            email=email.strip() if email else None,
            phone=phone.strip() if phone else None
        )
    
    def to_legacy_flag(self) -> str:
        """
        Convert the fraud protection status to legacy COBOL format.
        
        Returns:
            'Y' if fraud protected, 'N' otherwise
            
        Example:
            >>> client = Client(client_id="C001", name="John Doe", is_fraud_protected=True)
            >>> client.to_legacy_flag()
            'Y'
        """
        return 'Y' if self.is_fraud_protected else 'N'

# Made with Bob
