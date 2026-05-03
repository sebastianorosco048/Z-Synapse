"""
Validation Result DTO

This module defines the Data Transfer Object for fraud validation results.
Replaces the response code pattern from VALFRAUD.cpy.
"""

from dataclasses import dataclass
from typing import Optional

from ...domain.entities.client import Client


@dataclass(frozen=True)
class ValidationResult:
    """
    Result of a fraud validation operation.
    
    This DTO encapsulates the outcome of fraud validation, replacing the
    procedural response code pattern from VALFRAUD.cpy with a structured
    object that contains all relevant information.
    
    Response codes map to the legacy COBOL system:
    - 0: Transaction approved (maps to WS-RESP-CODE = 0)
    - 403: Transaction rejected due to fraud detection (maps to WS-RESP-CODE = 403)
    - 400: Invalid request data
    - 500: Internal error
    
    Attributes:
        is_approved: Whether the transaction was approved
        response_code: HTTP-style response code
        message: Human-readable message explaining the result
        reason: Specific reason for rejection (if applicable)
        updated_client: Client with updated fraud protection status (if applicable)
        metadata: Additional metadata about the validation
    """
    
    is_approved: bool
    response_code: int
    message: str
    reason: Optional[str] = None
    updated_client: Optional[Client] = None
    metadata: Optional[dict] = None
    
    def __post_init__(self) -> None:
        """
        Validate the result data after initialization.
        
        Raises:
            ValueError: If response_code is invalid or inconsistent with is_approved
        """
        # Validate response code
        valid_codes = {0, 400, 403, 500}
        if self.response_code not in valid_codes:
            raise ValueError(
                f"Invalid response code: {self.response_code}. "
                f"Valid codes are: {valid_codes}"
            )
        
        # Validate consistency between is_approved and response_code
        if self.is_approved and self.response_code != 0:
            raise ValueError(
                f"Approved transactions must have response code 0, "
                f"got {self.response_code}"
            )
        
        if not self.is_approved and self.response_code == 0:
            raise ValueError(
                "Rejected transactions cannot have response code 0"
            )
    
    @classmethod
    def approved(
        cls,
        message: str = "Transaction approved",
        updated_client: Optional[Client] = None,
        metadata: Optional[dict] = None
    ) -> 'ValidationResult':
        """
        Create an approved validation result.
        
        This factory method creates a ValidationResult for approved transactions,
        replacing the GO TO 1400-APPROVE-TRANSACTION pattern from VALFRAUD.cpy.
        
        Args:
            message: Success message
            updated_client: Client with updated status (if applicable)
            metadata: Additional metadata
            
        Returns:
            ValidationResult with is_approved=True and response_code=0
            
        Example:
            >>> result = ValidationResult.approved(
            ...     message="Low-risk FUND transaction approved"
            ... )
            >>> result.is_approved
            True
            >>> result.response_code
            0
        """
        return cls(
            is_approved=True,
            response_code=0,
            message=message,
            reason=None,
            updated_client=updated_client,
            metadata=metadata
        )
    
    @classmethod
    def rejected(
        cls,
        reason: str,
        message: Optional[str] = None,
        response_code: int = 403,
        updated_client: Optional[Client] = None,
        metadata: Optional[dict] = None
    ) -> 'ValidationResult':
        """
        Create a rejected validation result.
        
        This factory method creates a ValidationResult for rejected transactions,
        replacing the GO TO 1300-REJECT-TRANSACTION pattern from VALFRAUD.cpy.
        
        Args:
            reason: Specific reason for rejection
            message: Human-readable message (defaults to "Transaction rejected: {reason}")
            response_code: HTTP-style response code (default: 403)
            updated_client: Client with updated status (if applicable)
            metadata: Additional metadata
            
        Returns:
            ValidationResult with is_approved=False
            
        Example:
            >>> result = ValidationResult.rejected(
            ...     reason="HIGH AMOUNT WITHOUT PROTECTION",
            ...     response_code=403
            ... )
            >>> result.is_approved
            False
            >>> result.reason
            'HIGH AMOUNT WITHOUT PROTECTION'
        """
        if message is None:
            message = f"Transaction rejected: {reason}"
        
        return cls(
            is_approved=False,
            response_code=response_code,
            message=message,
            reason=reason,
            updated_client=updated_client,
            metadata=metadata
        )
    
    @classmethod
    def error(
        cls,
        message: str,
        response_code: int = 500,
        metadata: Optional[dict] = None
    ) -> 'ValidationResult':
        """
        Create an error validation result.
        
        This factory method creates a ValidationResult for system errors
        that prevent validation from completing.
        
        Args:
            message: Error message
            response_code: HTTP-style response code (default: 500)
            metadata: Additional metadata
            
        Returns:
            ValidationResult with is_approved=False and error code
            
        Example:
            >>> result = ValidationResult.error(
            ...     message="Database connection failed",
            ...     response_code=500
            ... )
            >>> result.response_code
            500
        """
        return cls(
            is_approved=False,
            response_code=response_code,
            message=message,
            reason="SYSTEM_ERROR",
            updated_client=None,
            metadata=metadata
        )
    
    def to_dict(self) -> dict:
        """
        Convert the ValidationResult to a dictionary representation.
        
        Useful for serialization, logging, and API responses.
        
        Returns:
            Dictionary representation of the validation result
            
        Example:
            >>> result = ValidationResult.approved()
            >>> result.to_dict()
            {'is_approved': True, 'response_code': 0, 'message': '...', ...}
        """
        result_dict = {
            'is_approved': self.is_approved,
            'response_code': self.response_code,
            'message': self.message,
            'reason': self.reason
        }
        
        if self.updated_client:
            result_dict['updated_client'] = self.updated_client.to_dict()
        
        if self.metadata:
            result_dict['metadata'] = self.metadata
        
        return result_dict
    
    def to_legacy_response(self) -> dict:
        """
        Convert the ValidationResult to legacy COBOL response format.
        
        This method provides backward compatibility with the legacy system
        by converting the modern ValidationResult to the format expected
        by VALFRAUD.cpy callers.
        
        Returns:
            Dictionary with legacy response fields
            
        Example:
            >>> result = ValidationResult.approved()
            >>> result.to_legacy_response()
            {'WS-RESP-CODE': 0, 'WS-RESP-MSG': '...', ...}
        """
        legacy_response = {
            'WS-RESP-CODE': self.response_code,
            'WS-RESP-MSG': self.message
        }
        
        if self.reason:
            legacy_response['WS-REJECT-REASON'] = self.reason
        
        if self.updated_client:
            legacy_response['FLG-SEGURO-FRAUDE'] = self.updated_client.to_legacy_flag()
        
        return legacy_response
    
    def is_success(self) -> bool:
        """
        Check if the validation was successful (approved or no errors).
        
        Returns:
            True if the transaction was approved
        """
        return self.is_approved
    
    def is_rejection(self) -> bool:
        """
        Check if the validation resulted in rejection.
        
        Returns:
            True if the transaction was rejected (403 response code)
        """
        return not self.is_approved and self.response_code == 403
    
    def is_error(self) -> bool:
        """
        Check if the validation resulted in a system error.
        
        Returns:
            True if there was a system error (400 or 500 response code)
        """
        return not self.is_approved and self.response_code in (400, 500)

# Made with Bob
