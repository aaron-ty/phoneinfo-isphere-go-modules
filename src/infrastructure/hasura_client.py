import httpx
import logging
import re
from typing import Optional, Dict, Any
from src.core.config import settings
from src.domain.models import ErrorResponse, EnhancementStatus
from src.core.logging import logger

class HasuraClient:
    """Client for interacting with Hasura GraphQL endpoint"""
    
    def __init__(self):
        self.endpoint = settings.HASURA_ENDPOINT
        self.admin_secret = settings.HASURA_ADMIN_SECRET
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def find_one_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        """
        Find phone information in Rossvyaz database via Hasura
        """
        try:
            # Extract region code and number from Russian phone format
            if phone.startswith('+7') and len(phone) == 12:
                region_code = int(phone[2:5])
                part_of_number = int(phone[5:])
                logger.debug(f"Extracted region_code: {region_code}, number: {part_of_number} from {phone}")
            else:
                logger.warning(f"Invalid Russian phone format: {phone}")
                return None
            
            query = """
            query ($regionCode: Int!, $number: Int!) {
                rossvyaz_rossvyaz(where: {
                    abcdef: {_eq: $regionCode},
                    phone_poolstart: {_lte: $number},
                    phone_poolend: {_gte: $number},
                }, limit: 2) {
                    operator
                    regions
                    regioncode
                }
            }
            """
            
            variables = {
                "regionCode": region_code,
                "number": part_of_number
            }
            
            headers = {"Content-Type": "application/json"}
            if self.admin_secret:
                headers["X-Hasura-Admin-Secret"] = self.admin_secret
            else:
                logger.warning("No Hasura admin secret configured")
            
            response = await self.client.post(
                self.endpoint,
                json={"query": query, "variables": variables},
                headers=headers
            )
            
            response.raise_for_status()
            data = response.json()
            
            if "errors" in data:
                error_msg = f"Hasura GraphQL errors: {data['errors']}"
                logger.error(error_msg)
                raise Exception(error_msg)
            
            collection = data.get("data", {}).get("rossvyaz_rossvyaz", [])
            logger.debug(f"Hasura returned {len(collection)} results")
            
            if collection:
                result = collection[0]
                logger.info(f"Found Rossvyaz data: operator={result.get('operator')}, regions={result.get('regions')}")
                return result
            
            return None
            
        except httpx.HTTPError as e:
            error_msg = f"Hasura HTTP error for phone {phone}: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except ValueError as e:
            error_msg = f"Phone format error for {phone}: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error querying Hasura for phone {phone}: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    async def close(self):
        await self.client.aclose()