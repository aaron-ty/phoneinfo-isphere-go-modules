import httpx
import logging
from typing import List
from src.core.config import settings
from src.domain.models import ValidatorRequest, ValidatorResponseItem, ValidationResult

from src.core.logging import logger

class ValidatorClient:
    """Client for SMK-RK Validator service - only for data type detection"""
    
    def __init__(self):
        self.endpoint = settings.VALIDATOR_URL
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def detect_data_types(self, queries: List[str]) -> List[ValidatorResponseItem]:
        """
        Call validator service to detect data types of input queries
        """
        try:
            logger.info(f"Detecting data types for {len(queries)} queries via validator")
            
            request_data = ValidatorRequest(query=queries)
            
            response = await self.client.post(
                self.endpoint,
                json=request_data.dict(),
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"sfera common controller Validator returned {len(data)} type detections")
                
                # Convert to our response format
                results = []
                for item in data:
                    try:
                        # Ensure proper structure
                        if 'body' in item and 'request_data' in item['body']:
                            results.append(ValidatorResponseItem(**item))
                        else:
                            logger.warning(f"Invalid sfera common controller validator response structure: {item}")
                            # Create fallback for this item
                            fallback = self._create_fallback_detection(
                                item.get('body', {}).get('request_data', 'unknown')
                            )
                            results.append(fallback)
                    except Exception as e:
                        logger.error(f"Error parsing validator item: {e}")
                        fallback = self._create_fallback_detection('unknown')
                        results.append(fallback)
                
                return results
            else:
                logger.warning(f"Validator returned status {response.status_code}, using fallback detection")
                return self._create_fallback_detections(queries)
                
        except httpx.RequestError as e:
            logger.warning(f"Validator request failed: {str(e)}, using fallback detection")
            return self._create_fallback_detections(queries)
        except Exception as e:
            logger.error(f"Unexpected error during type detection: {str(e)}, using fallback detection")
            return self._create_fallback_detections(queries)
    
    def _create_fallback_detections(self, queries: List[str]) -> List[ValidatorResponseItem]:
        """Create fallback type detection when validator is unavailable"""
        return [self._create_fallback_detection(query) for query in queries]
    
    def _create_fallback_detection(self, query: str) -> ValidatorResponseItem:
        """Create fallback type detection for a single query"""
        # Simple type detection as fallback
        cleaned_query = query.strip()
        
        # Basic phone detection
        if self._looks_like_phone(cleaned_query):
            data_type = "phone"
        # Basic email detection  
        elif "@" in cleaned_query and "." in cleaned_query:
            data_type = "email"
        else:
            data_type = "unknown"
        
        return ValidatorResponseItem(
            headers={"sender": "tw.tools.validator"},
            body=ValidationResult(
                request_data=query,
                type=data_type,
                clean_data=cleaned_query,
                extra={"fallback_detection": True, "note": "sfera common controller, Validator service unavailable"}
            )
        )
    
    def _looks_like_phone(self, text: str) -> bool:
        """Basic phone number pattern detection"""
        # Remove common formatting
        cleaned = ''.join(c for c in text if c.isdigit() or c == '+')
        
        # Check if it looks like a phone number
        if cleaned.startswith('+') and len(cleaned) > 7:
            return True
        elif cleaned.isdigit() and 7 <= len(cleaned) <= 15:
            return True
        return False
    
    async def close(self):
        await self.client.aclose()