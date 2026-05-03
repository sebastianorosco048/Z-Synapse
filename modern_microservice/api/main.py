"""
FastAPI Application for Fraud Validation Service

REST API that exposes the fraud validation microservice.
Provides OpenAPI/Swagger documentation and production-ready endpoints.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, Any
import logging

from .models import (
    TransactionRequest,
    ValidationResponse,
    HealthResponse,
    ErrorResponse,
    BatchTransactionRequest,
    BatchValidationResponse
)
from ..fraud_service import FraudValidationService
from ..infrastructure.config.fraud_config import FraudConfig
from ..infrastructure.logging.fraud_logger import FraudLogger
from ..domain.exceptions.fraud_exceptions import (
    FraudValidationException,
    InvalidAmountException
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create FastAPI application
app = FastAPI(
    title="Fraud Validation API",
    description="""
    Modern fraud validation microservice that replaces legacy COBOL VALFRAUD.cpy.
    
    ## Features
    
    * **Zero GO TO statements** - Clean, structured code
    * **Type-safe** - Full validation with Pydantic
    * **Configurable** - Externalized business rules
    * **Observable** - Structured logging
    * **Testable** - Dependency injection
    
    ## Business Rules
    
    * **R1**: Transactions > $5000 are high-risk
    * **R2**: High-risk without protection → Rejected (403)
    * **R3**: High-risk with protection → Approved (0)
    * **R4**: Low-risk with invalid type → Rejected (403)
    * **R5**: Low-risk FUND transactions → Approved (0)
    
    ## Response Codes
    
    * **0**: Transaction approved
    * **400**: Invalid request data
    * **403**: Transaction rejected (fraud detected)
    * **500**: Internal server error
    """,
    version="1.0.0",
    contact={
        "name": "Synapse-Z Team",
        "email": "support@synapse-z.com"
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    }
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize service
fraud_service = FraudValidationService(
    config=FraudConfig.production(),
    logger=FraudLogger()
)


@app.exception_handler(FraudValidationException)
async def fraud_validation_exception_handler(request, exc: FraudValidationException):
    """Handle fraud validation exceptions."""
    return JSONResponse(
        status_code=exc.code,
        content={
            "error": "FraudValidationException",
            "message": exc.message,
            "details": {
                "reason": getattr(exc, 'reason', None)
            }
        }
    )


@app.exception_handler(InvalidAmountException)
async def invalid_amount_exception_handler(request, exc: InvalidAmountException):
    """Handle invalid amount exceptions."""
    return JSONResponse(
        status_code=400,
        content={
            "error": "InvalidAmountException",
            "message": exc.message,
            "details": {
                "amount": exc.amount
            }
        }
    )


@app.exception_handler(ValueError)
async def value_error_handler(request, exc: ValueError):
    """Handle value errors."""
    return JSONResponse(
        status_code=400,
        content={
            "error": "ValueError",
            "message": str(exc),
            "details": None
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle unexpected exceptions."""
    logging.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "An unexpected error occurred",
            "details": None
        }
    )


@app.get(
    "/",
    summary="Root endpoint",
    description="Returns basic API information",
    tags=["General"]
)
async def root():
    """Root endpoint with API information."""
    return {
        "service": "Fraud Validation API",
        "version": "1.0.0",
        "status": "operational",
        "documentation": "/docs",
        "health": "/health"
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check service health and configuration",
    tags=["General"]
)
async def health_check():
    """
    Health check endpoint.
    
    Returns the current health status of the service along with
    configuration information.
    """
    return fraud_service.health_check()


@app.post(
    "/api/v1/validate",
    response_model=ValidationResponse,
    status_code=status.HTTP_200_OK,
    summary="Validate transaction",
    description="Validate a single transaction against fraud detection rules",
    tags=["Fraud Validation"],
    responses={
        200: {
            "description": "Validation completed successfully",
            "model": ValidationResponse
        },
        400: {
            "description": "Invalid request data",
            "model": ErrorResponse
        },
        403: {
            "description": "Transaction rejected (fraud detected)",
            "model": ValidationResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def validate_transaction(request: TransactionRequest):
    """
    Validate a transaction against fraud detection rules.
    
    This endpoint implements the core business logic from VALFRAUD.cpy:
    
    - **High-risk transactions** (> $5000) require fraud protection
    - **Low-risk transactions** must be of type FUND
    - Returns approval/rejection decision with detailed reasoning
    
    **Example Request:**
    ```json
    {
        "transaction_id": "TRX001",
        "origin_account": "ACC001",
        "destination_account": "ACC002",
        "amount": "3000.00",
        "transaction_type": "FUND",
        "client_id": "C001",
        "client_name": "John Doe",
        "is_fraud_protected": false
    }
    ```
    
    **Example Response (Approved):**
    ```json
    {
        "is_approved": true,
        "response_code": 0,
        "message": "Low-risk FUND transaction approved",
        "reason": null,
        "metadata": {
            "amount": "3000.00",
            "transaction_type": "FUND",
            "risk_level": "LOW"
        }
    }
    ```
    """
    try:
        result = fraud_service.validate_transaction(
            transaction_id=request.transaction_id,
            origin_account=request.origin_account,
            destination_account=request.destination_account,
            amount=request.amount,
            transaction_type=request.transaction_type,
            client_id=request.client_id,
            client_name=request.client_name,
            is_fraud_protected=request.is_fraud_protected,
            timestamp=request.timestamp,
            transaction_description=request.description,
            transaction_reference=request.reference,
            client_email=request.client_email,
            client_phone=request.client_phone
        )
        
        # Convert to response model
        response_data = {
            "is_approved": result.is_approved,
            "response_code": result.response_code,
            "message": result.message,
            "reason": result.reason,
            "metadata": result.metadata
        }
        
        if result.updated_client:
            response_data["updated_client"] = result.updated_client.to_dict()
        
        return ValidationResponse(**response_data)
        
    except (FraudValidationException, InvalidAmountException, ValueError) as e:
        # These are handled by exception handlers
        raise
    except Exception as e:
        logging.error(f"Unexpected error in validate_transaction: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.post(
    "/api/v1/validate/batch",
    response_model=BatchValidationResponse,
    status_code=status.HTTP_200_OK,
    summary="Validate multiple transactions",
    description="Validate multiple transactions in a single request",
    tags=["Fraud Validation"],
    responses={
        200: {
            "description": "Batch validation completed",
            "model": BatchValidationResponse
        },
        400: {
            "description": "Invalid request data",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def validate_batch(request: BatchTransactionRequest):
    """
    Validate multiple transactions in batch.
    
    This endpoint allows validating up to 100 transactions in a single request.
    Each transaction is validated independently, and results are returned
    along with summary statistics.
    
    **Example Request:**
    ```json
    {
        "transactions": [
            {
                "transaction_id": "TRX001",
                "origin_account": "ACC001",
                "destination_account": "ACC002",
                "amount": "3000.00",
                "transaction_type": "FUND",
                "client_id": "C001",
                "client_name": "John Doe",
                "is_fraud_protected": false
            },
            {
                "transaction_id": "TRX002",
                "origin_account": "ACC003",
                "destination_account": "ACC004",
                "amount": "6000.00",
                "transaction_type": "FUND",
                "client_id": "C002",
                "client_name": "Jane Smith",
                "is_fraud_protected": true
            }
        ]
    }
    ```
    """
    try:
        results = []
        approved_count = 0
        rejected_count = 0
        error_count = 0
        
        for trx_request in request.transactions:
            try:
                result = fraud_service.validate_transaction(
                    transaction_id=trx_request.transaction_id,
                    origin_account=trx_request.origin_account,
                    destination_account=trx_request.destination_account,
                    amount=trx_request.amount,
                    transaction_type=trx_request.transaction_type,
                    client_id=trx_request.client_id,
                    client_name=trx_request.client_name,
                    is_fraud_protected=trx_request.is_fraud_protected,
                    timestamp=trx_request.timestamp,
                    transaction_description=trx_request.description,
                    transaction_reference=trx_request.reference,
                    client_email=trx_request.client_email,
                    client_phone=trx_request.client_phone
                )
                
                response_data = {
                    "is_approved": result.is_approved,
                    "response_code": result.response_code,
                    "message": result.message,
                    "reason": result.reason,
                    "metadata": result.metadata
                }
                
                if result.updated_client:
                    response_data["updated_client"] = result.updated_client.to_dict()
                
                results.append(ValidationResponse(**response_data))
                
                if result.is_approved:
                    approved_count += 1
                elif result.response_code == 403:
                    rejected_count += 1
                else:
                    error_count += 1
                    
            except FraudValidationException as e:
                # Handle domain-specific validation errors (includes InvalidAmountException)
                logging.warning(
                    f"Validation error for transaction {trx_request.transaction_id}: {e.message}",
                    extra={
                        "transaction_id": trx_request.transaction_id,
                        "client_id": trx_request.client_id,
                        "error_type": "validation_error",
                        "error_code": e.code
                    }
                )
                error_count += 1
                results.append(ValidationResponse(
                    is_approved=False,
                    response_code=e.code,
                    message="Transaction validation failed",
                    reason=e.message,
                    metadata={
                        "transaction_id": trx_request.transaction_id,
                        "error_category": "VALIDATION_ERROR"
                    },
                    updated_client=None
                ))
            except Exception as e:
                # Handle unexpected system errors
                logging.error(
                    f"Unexpected error validating transaction {trx_request.transaction_id}",
                    exc_info=True,
                    extra={
                        "transaction_id": trx_request.transaction_id,
                        "client_id": trx_request.client_id,
                        "error_type": "system_error",
                        "exception_class": e.__class__.__name__
                    }
                )
                error_count += 1
                results.append(ValidationResponse(
                    is_approved=False,
                    response_code=500,
                    message="Internal processing error occurred",
                    reason="SYSTEM_ERROR",
                    metadata={
                        "transaction_id": trx_request.transaction_id,
                        "error_category": "SYSTEM_ERROR"
                    },
                    updated_client=None
                ))
        
        return BatchValidationResponse(
            results=results,
            summary={
                "total": len(request.transactions),
                "approved": approved_count,
                "rejected": rejected_count,
                "errors": error_count
            }
        )
        
    except Exception as e:
        logging.error(f"Unexpected error in validate_batch: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get(
    "/api/v1/config",
    summary="Get current configuration",
    description="Retrieve the current fraud detection configuration",
    tags=["Configuration"]
)
async def get_config():
    """
    Get the current fraud detection configuration.
    
    Returns the active business rule thresholds and parameters.
    """
    config = fraud_service.get_config()
    return config.to_dict()


if __name__ == "__main__":
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "modern_microservice.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

# Made with Bob
