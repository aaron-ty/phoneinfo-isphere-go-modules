from fastapi import APIRouter, Depends
from datetime import datetime

from src.domain.models import SearchRequest, SearchResponse, PhoneInput, SferaResponse, EnhancementStatus
from src.controllers import SearchController
from src.infrastructure.hasura_client import HasuraClient
from src.infrastructure.validator_client import ValidatorClient
from src.services.phone_service import PhoneService
from src.domain.services import DataProcessingService
from src.core.logging import logger
from src.core.config import settings

router = APIRouter()

def get_search_controller() -> SearchController:
    hasura_client = HasuraClient()
    validator_client = ValidatorClient()
    phone_service = PhoneService(hasura_client)
    data_processing_service = DataProcessingService(phone_service)
    return SearchController(data_processing_service, validator_client)

@router.post("/search", response_model=SearchResponse)
async def search_queries(
    search_request: SearchRequest,
    controller: SearchController = Depends(get_search_controller)
):
    """
    Main search endpoint - uses validator for type detection
    """
    return await controller.search(search_request)

@router.post("/phones/parse", response_model=SferaResponse)
async def parse_phone_direct(phone_input: PhoneInput):
    """
    Direct phone parsing endpoint (bypasses validator)
    """
    try:
        hasura_client = HasuraClient()
        phone_service = PhoneService(hasura_client)
        
        # Direct phone parsing without validator
        phone_output = await phone_service.parse_phone(phone_input.phone)
        
        # Build enhancement information
        enhancement_info = {
            "rossvyaz_enhancement_status": phone_output.rossvyaz_enhancement_status,
            "rossvyaz_enhancement_applied": phone_output.rossvyaz_enhancement_status == EnhancementStatus.SUCCESS
        }
        
        if phone_output.rossvyaz_enhancement_error:
            enhancement_info["rossvyaz_enhancement_error"] = phone_output.rossvyaz_enhancement_error
        
        # Clean body for response
        phone_body = phone_output.dict(exclude_none=True)
        phone_body.pop('rossvyaz_enhancement_status', None)
        phone_body.pop('rossvyaz_enhancement_error', None)
        
        return SferaResponse(
            headers={"sender": settings.SERVICE_NAME},
            body=phone_body,
            extra={
                "request_data": phone_input.phone,
                "processing_timestamp": datetime.utcnow().isoformat(),
                "status": "success",
                "validator_used": False,
                "rossvyaz_enhancement": enhancement_info
            }
        )
        
    except Exception as e:
        logger.error(f"Direct phone parsing error: {str(e)}")
        return SferaResponse(
            headers={"sender": settings.SERVICE_NAME},
            body={"error": str(e)},
            extra={
                "request_data": phone_input.phone,
                "processing_timestamp": datetime.utcnow().isoformat(),
                "status": "error",
                "validator_used": False,
                "rossvyaz_enhancement": {
                    "status": EnhancementStatus.FAILED,
                    "error": "Could not attempt enhancement due to processing error"
                }
            }
        )