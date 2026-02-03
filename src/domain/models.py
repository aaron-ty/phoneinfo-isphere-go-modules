from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class EnhancementStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    NOT_APPLICABLE = "not_applicable"
    NOT_ATTEMPTED = "not_attempted"

class ErrorResponse(BaseModel):
    error: str

class PhoneInput(BaseModel):
    phone: str

class PhoneOutput(BaseModel):
    source: Optional[str] = None
    type: Optional[str] = None
    provider: Optional[str] = None
    phone: Optional[str] = None
    country_code: Optional[str] = None
    country: Optional[str] = None
    city_code: Optional[str] = None
    city: Optional[str] = None
    number: Optional[str] = None
    extension: Optional[str] = None
    timezone: Optional[str] = None
    region: Optional[List[str]] = None
    region_code: Optional[int] = None
    # Add enhancement status fields
    rossvyaz_enhancement_status: Optional[EnhancementStatus] = None
    rossvyaz_enhancement_error: Optional[str] = None

class ValidatorRequest(BaseModel):
    query: List[str]

class ValidationResult(BaseModel):
    request_data: str
    type: str
    clean_data: str
    extra: Dict[str, Any] = Field(default_factory=dict)

class ValidatorResponseItem(BaseModel):
    headers: Dict[str, str]
    body: ValidationResult

class SferaResponse(BaseModel):
    headers: Dict[str, str]
    body: Dict[str, Any]
    extra: Dict[str, Any]

class SearchRequest(BaseModel):
    queries: List[str]

class SearchResponse(BaseModel):
    results: List[SferaResponse]
    timestamp: datetime

class EnhancementResult(BaseModel):
    status: EnhancementStatus
    error_message: Optional[str] = None
    details: Dict[str, Any] = Field(default_factory=dict)