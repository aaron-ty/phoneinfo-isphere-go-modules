import logging
from datetime import datetime
from src.domain.models import SferaResponse, ValidatorResponseItem, EnhancementStatus
from src.services.phone_service import PhoneService

from src.core.logging import logger
from src.core.config import settings

class DataProcessingService:
    """Domain service that routes processing based on validator detection"""
    
    def __init__(self, phone_service: PhoneService):
        self.phone_service = phone_service
    
    async def process_query(self, validator_result: ValidatorResponseItem) -> SferaResponse:
        """
        Process a single query based on its validated type from validator service
        """
        query_data = validator_result.body
        request_data = query_data.request_data
        data_type = query_data.type
        
        logger.info(f"Processing {data_type} query: {request_data}")
        
        try:
            if data_type == "phone":
                return await self._process_phone(request_data, validator_result)
            else:
                return self._create_unsupported_response(request_data, data_type, validator_result)
                
        except Exception as e:
            logger.error(f"Error processing {data_type} query {request_data}: {str(e)}")
            return self._create_error_response(request_data, data_type, str(e), validator_result)
    
    async def _process_phone(self, phone: str, validator_result: ValidatorResponseItem) -> SferaResponse:
        """Process phone number using core phone service"""
        # Use core phone service
        phone_output = await self.phone_service.parse_phone(phone)
        
        # Build enhancement information for extra field
        enhancement_info = {
            "rossvyaz_enhancement_status": phone_output.rossvyaz_enhancement_status,
            "rossvyaz_enhancement_applied": phone_output.rossvyaz_enhancement_status == EnhancementStatus.SUCCESS
        }
        
        if phone_output.rossvyaz_enhancement_error:
            enhancement_info["rossvyaz_enhancement_error"] = phone_output.rossvyaz_enhancement_error
        
        # Remove enhancement fields from main body to keep it clean
        phone_body = phone_output.dict(exclude_none=True)
        phone_body.pop('rossvyaz_enhancement_status', None)
        phone_body.pop('rossvyaz_enhancement_error', None)
        
        return SferaResponse(
            headers={"sender": "sfera.phone.service"},
            body=phone_body,
            extra={
                "request_data": phone,
                "clean_data": validator_result.body.clean_data,
                "validation_data": validator_result.body.extra,
                "processing_timestamp": datetime.utcnow().isoformat(),
                "status": "success",
                "validator_used": not validator_result.body.extra.get('fallback_detection', False),
                "rossvyaz_enhancement": enhancement_info
            }
        )
    
    def _create_unsupported_response(self, request_data: str, data_type: str, validator_result: ValidatorResponseItem) -> SferaResponse:
        """Response for data types we don't support"""
        return SferaResponse(
            headers={"sender": settings.SERVICE_NAME},
            body={"error": f"Unsupported data type: {data_type}"},
            extra={
                "request_data": request_data,
                "clean_data": validator_result.body.clean_data,
                "validation_data": validator_result.body.extra,
                "processing_timestamp": datetime.utcnow().isoformat(),
                "status": "unsupported_type",
                "validator_used": not validator_result.body.extra.get('fallback_detection', False),
                "rossvyaz_enhancement": {
                    "status": EnhancementStatus.NOT_APPLICABLE,
                    "reason": f"Data type {data_type} not supported for Rossvyaz enhancement"
                }
            }
        )
    
    def _create_error_response(self, request_data: str, data_type: str, error_msg: str, validator_result: ValidatorResponseItem) -> SferaResponse:
        """Error response following Sfera format"""
        return SferaResponse(
            headers={"sender": settings.SERVICE_NAME},
            body={"error": error_msg},
            extra={
                "request_data": request_data,
                "data_type": data_type,
                "clean_data": validator_result.body.clean_data,
                "validation_data": validator_result.body.extra,
                "processing_timestamp": datetime.utcnow().isoformat(),
                "status": "error",
                "validator_used": not validator_result.body.extra.get('fallback_detection', False),
                "rossvyaz_enhancement": {
                    "status": EnhancementStatus.FAILED,
                    "error": "Could not attempt enhancement due to processing error"
                }
            }
        )