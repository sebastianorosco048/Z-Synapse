"""
API Request and Response Models

Pydantic models for FastAPI request/response validation and documentation.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, validator


class TransactionRequest(BaseModel):
    """
    Request model for transaction validation.
    
    This model validates incoming API requests and provides automatic
    OpenAPI documentation.
    """
    
    transaction_id: str = Field(
        description="Unique transaction identifier",
        examples=["TRX001"],
        min_length=1,
        max_length=50
    )
    
    origin_account: str = Field(
        description="Account from which funds are transferred",
        examples=["ACC001"],
        min_length=1,
        max_length=50
    )
    
    destination_account: str = Field(
        description="Account to which funds are transferred",
        examples=["ACC002"],
        min_length=1,
        max_length=50
    )
    
    amount: str = Field(
        description="Transaction amount (decimal string)",
        examples=["3000.00"],
        pattern=r'^\d+(\.\d{1,2})?$'
    )
    
    transaction_type: str = Field(
        description="Transaction type code (FUND, WDRL, DPST)",
        examples=["FUND"],
        pattern=r'^(FUND|WDRL|DPST)$'
    )
    
    client_id: str = Field(
        description="Client identifier",
        examples=["C001"],
        min_length=1,
        max_length=50
    )
    
    client_name: str = Field(
        description="Client full name",
        examples=["John Doe"],
        min_length=1,
        max_length=200
    )
    
    is_fraud_protected: bool = Field(
        description="Whether client has fraud protection enabled",
        examples=[False]
    )
    
    timestamp: Optional[datetime] = Field(
        default=None,
        description="Transaction timestamp (ISO 8601 format)",
        examples=["2026-05-03T05:00:00Z"]
    )
    
    description: Optional[str] = Field(
        default=None,
        description="Optional transaction description",
        examples=["Monthly transfer"],
        max_length=500
    )
    
    reference: Optional[str] = Field(
        default=None,
        description="Optional external reference number",
        examples=["REF-12345"],
        max_length=100
    )
    
    client_email: Optional[str] = Field(
        default=None,
        description="Optional client email",
        examples=["john.doe@example.com"],
        max_length=200
    )
    
    client_phone: Optional[str] = Field(
        default=None,
        description="Optional client phone number",
        examples=["+1-555-0123"],
        max_length=50
    )
    
    @validator('amount')
    def validate_amount(cls, v):
        """Validate that amount is a valid decimal."""
        try:
            amount = Decimal(v)
            if amount <= 0:
                raise ValueError("Amount must be greater than zero")
            return v
        except Exception as e:
            raise ValueError(f"Invalid amount format: {str(e)}")
    
    class Config:
        schema_extra = {
            "example": {
                "transaction_id": "TRX001",
                "origin_account": "ACC001",
                "destination_account": "ACC002",
                "amount": "3000.00",
                "transaction_type": "FUND",
                "client_id": "C001",
                "client_name": "John Doe",
                "is_fraud_protected": False
            }
        }


class ValidationResponse(BaseModel):
    """
    Response model for transaction validation.
    
    This model structures the API response and provides automatic
    OpenAPI documentation.
    """
    
    is_approved: bool = Field(
        description="Whether the transaction was approved",
        examples=[True]
    )
    
    response_code: int = Field(
        description="Response code (0=approved, 403=rejected, 400=bad request, 500=error)",
        examples=[0]
    )
    
    message: str = Field(
        description="Human-readable message explaining the result",
        examples=["Low-risk FUND transaction approved"]
    )
    
    reason: Optional[str] = Field(
        default=None,
        description="Specific reason for rejection (if rejected)",
        examples=[None]
    )
    
    metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional metadata about the validation",
        examples=[{
            "amount": "3000.00",
            "transaction_type": "FUND",
            "risk_level": "LOW"
        }]
    )
    
    updated_client: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Updated client information (if fraud protection was enabled)",
        examples=[None]
    )
    
    class Config:
        schema_extra = {
            "example": {
                "is_approved": True,
                "response_code": 0,
                "message": "Low-risk FUND transaction approved",
                "reason": None,
                "metadata": {
                    "amount": "3000.00",
                    "transaction_type": "FUND",
                    "risk_level": "LOW"
                }
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    
    status: str = Field(
        description="Service health status",
        examples=["healthy"]
    )
    
    service: str = Field(
        description="Service name",
        examples=["fraud-validation"]
    )
    
    version: str = Field(
        description="Service version",
        examples=["1.0.0"]
    )
    
    config: Dict[str, Any] = Field(
        description="Current configuration summary",
        examples=[{
            "high_risk_threshold": "5000.00",
            "allowed_low_risk_types": ["FUND"]
        }]
    )


class ErrorResponse(BaseModel):
    """Response model for error responses."""
    
    error: str = Field(
        description="Error type",
        examples=["ValidationError"]
    )
    
    message: str = Field(
        description="Error message",
        examples=["Invalid transaction amount"]
    )
    
    details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional error details",
        examples=[None]
    )
    
    class Config:
        schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid transaction amount",
                "details": {
                    "field": "amount",
                    "value": "-100.00"
                }
            }
        }


class BatchTransactionRequest(BaseModel):
    """Request model for batch transaction validation."""
    
    transactions: list[TransactionRequest] = Field(
        description="List of transactions to validate",
        min_length=1,
        max_length=100
    )
    
    class Config:
        schema_extra = {
            "example": {
                "transactions": [
                    {
                        "transaction_id": "TRX001",
                        "origin_account": "ACC001",
                        "destination_account": "ACC002",
                        "amount": "3000.00",
                        "transaction_type": "FUND",
                        "client_id": "C001",
                        "client_name": "John Doe",
                        "is_fraud_protected": False
                    },
                    {
                        "transaction_id": "TRX002",
                        "origin_account": "ACC003",
                        "destination_account": "ACC004",
                        "amount": "6000.00",
                        "transaction_type": "FUND",
                        "client_id": "C002",
                        "client_name": "Jane Smith",
                        "is_fraud_protected": True
                    }
                ]
            }
        }


class BatchValidationResponse(BaseModel):
    """Response model for batch transaction validation."""
    
    results: list[ValidationResponse] = Field(
        description="List of validation results"
    )
    
    summary: Dict[str, int] = Field(
        description="Summary statistics",
        examples=[{
            "total": 2,
            "approved": 1,
            "rejected": 1,
            "errors": 0
        }]
    )

# Made with Bob
