import logging
from datetime import datetime
from src.domain.models import SearchRequest, SearchResponse, SferaResponse
from src.domain.services import DataProcessingService
from src.infrastructure.validator_client import ValidatorClient
from src.core.config import settings

from src.core.logging import logger

class SearchController:
    """Main controller that coordinates validator and processing services"""
    
    def __init__(self, data_processing_service: DataProcessingService, validator_client: ValidatorClient):
        self.data_processing_service = data_processing_service
        self.validator_client = validator_client
    
    async def search(self, search_request: SearchRequest) -> SearchResponse:
        """
        Main search endpoint: Validator → Processing → Sfera Response
        """
        try:
            logger.info(f"Processing search request with {len(search_request.queries)} queries")
            
            # Step 1: Call validator to detect data types
            validator_results = await self.validator_client.detect_data_types(search_request.queries)
            
            # Step 2: Process each query based on detected type
            results = []
            for i, validator_result in enumerate(validator_results):
                try:
                    result = await self.data_processing_service.process_query(validator_result)
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error processing query {search_request.queries[i]}: {str(e)}")
                    error_response = SferaResponse(
                        headers={"sender": settings.SERVICE_NAME},
                        body={"error": f"Processing failed: {str(e)}"},
                        extra={
                            "request_data": search_request.queries[i],
                            "processing_timestamp": datetime.utcnow().isoformat(),
                            "status": "processing_error"
                        }
                    )
                    results.append(error_response)
            
            logger.info(f"Search completed with {len(results)} results")
            return SearchResponse(
                results=results,
                timestamp=datetime.utcnow()
            )
            
        except Exception as e:
            logger.error(f"Search controller error: {str(e)}")
            
            # Return error responses for all queries
            error_results = []
            for query in search_request.queries:
                error_results.append(
                    SferaResponse(
                        headers={"sender": settings.SERVICE_NAME},
                        body={"error": f"System error: {str(e)}"},
                        extra={
                            "request_data": query,
                            "processing_timestamp": datetime.utcnow().isoformat(),
                            "status": "system_error"
                        }
                    )
                )
            
            return SearchResponse(
                results=error_results,
                timestamp=datetime.utcnow()
            )