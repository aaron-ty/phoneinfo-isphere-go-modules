import phonenumbers
import logging
from typing import Optional
from phonenumbers import carrier, timezone, geocoder
from src.infrastructure.hasura_client import HasuraClient
from src.domain.models import PhoneOutput, EnhancementStatus, EnhancementResult

from src.core.logging import logger

class PhoneService:
    """Core phone number parsing service - ONLY phone logic"""
    
    def __init__(self, hasura_client: HasuraClient):
        self.hasura_client = hasura_client
    
    async def parse_phone(self, phone_number: str) -> PhoneOutput:
        """
        Parse phone number using phonenumbers library and enhance with Hasura data
        This is the CORE LOGIC from the original Go code
        """
        try:
            # Parse phone number (same as Go version)
            num = phonenumbers.parse(phone_number, None)
            
            if not phonenumbers.is_valid_number(num):
                raise ValueError("Invalid phone number")
            
            output = PhoneOutput()
            
            # Resolve basic information (matching Go implementation)
            output.source = self._resolve_source(num, phone_number)
            output.type = self._resolve_type(num)
            output.provider = self._resolve_provider(num)
            output.phone = self._resolve_phone(num)
            output.country_code = self._resolve_country_code(num)
            output.country = self._resolve_country(num)
            output.city_code, output.number = self._resolve_city_code_with_number(num)
            output.city = self._resolve_city(num)
            output.extension = self._resolve_extension(num)
            output.timezone = self._resolve_timezone(num)
            
            # Enhance with Rossvyaz data for Russian numbers (same as Go)
            # Enhance with Rossvyaz data for Russian numbers with detailed tracking
            enhancement_result = await self._enhance_with_rossvyaz_data(output)
            output.rossvyaz_enhancement_status = enhancement_result.status
            output.rossvyaz_enhancement_error = enhancement_result.error_message
            
            return output
            
        except Exception as e:
            logger.error(f"Error parsing phone {phone_number}: {str(e)}")
            raise
    
    def _resolve_source(self, num: phonenumbers.PhoneNumber, raw_phone: str) -> str:
        """Get original phone input"""
        return raw_phone
    
    def _resolve_type(self, num: phonenumbers.PhoneNumber) -> str:
        """Determine phone type (mobile, landline, etc.)"""
        number_type = phonenumbers.number_type(num)
        type_map = {
            phonenumbers.PhoneNumberType.FIXED_LINE: "fixed line",
            phonenumbers.PhoneNumberType.MOBILE: "mobile", 
            phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: "fixed line|mobile",
            phonenumbers.PhoneNumberType.TOLL_FREE: "toll free",
            phonenumbers.PhoneNumberType.PREMIUM_RATE: "premium rate",
            phonenumbers.PhoneNumberType.SHARED_COST: "shared cost",
            phonenumbers.PhoneNumberType.VOIP: "voip",
            phonenumbers.PhoneNumberType.PERSONAL_NUMBER: "personal number",
            phonenumbers.PhoneNumberType.PAGER: "pager",
            phonenumbers.PhoneNumberType.UAN: "uan",
            phonenumbers.PhoneNumberType.VOICEMAIL: "voicemail",
            phonenumbers.PhoneNumberType.UNKNOWN: "unknown"
        }
        return type_map.get(number_type, "unknown")
    
    def _resolve_provider(self, num: phonenumbers.PhoneNumber) -> str:
        """Get carrier/provider information"""
        try:
            return carrier.name_for_number(num, "en") or ""
        except:
            return ""
    
    def _resolve_phone(self, num: phonenumbers.PhoneNumber) -> str:
        """Format phone in E164 format"""
        return phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.E164)
    
    def _resolve_country_code(self, num: phonenumbers.PhoneNumber) -> str:
        """Extract country code"""
        region_code = phonenumbers.region_code_for_number(num)
        return str(phonenumbers.country_code_for_region(region_code))
    
    def _resolve_country(self, num: phonenumbers.PhoneNumber) -> str:
        """Get country code"""
        return phonenumbers.region_code_for_number(num)
    
    def _resolve_city_code_with_number(self, num: phonenumbers.PhoneNumber) -> tuple:
        """Extract city code and number parts"""
        national = phonenumbers.national_significant_number(num)
        
        # This mimics the Go implementation
        city_code_length = phonenumbers.length_of_national_destination_code(num)
        if city_code_length > 0:
            city_code = national[:city_code_length]
            number_part = national[city_code_length:]
        else:
            city_code = ""
            number_part = national
        
        return city_code, number_part
    
    def _resolve_city(self, num: phonenumbers.PhoneNumber) -> str:
        """Get geographic location"""
        try:
            return geocoder.description_for_number(num, "en") or ""
        except:
            return ""
    
    def _resolve_extension(self, num: phonenumbers.PhoneNumber) -> str:
        """Get extension if present"""
        return num.extension or ""
    
    def _resolve_timezone(self, num: phonenumbers.PhoneNumber) -> str:
        """Get timezone information"""
        try:
            timezones = timezone.time_zones_for_number(num)
            return timezones[0] if timezones else ""
        except:
            return ""
    
    async def _enhance_with_rossvyaz_data(self, output: PhoneOutput) -> EnhancementResult:
        """
        Enhance Russian phone data with Rossvyaz information from Hasura
        Returns detailed enhancement status and error information
        """
        # Check if this is a Russian number that should be enhanced
        if not output.phone or not output.phone.startswith('+7'):
            return EnhancementResult(
                status=EnhancementStatus.NOT_APPLICABLE,
                error_message="Not a Russian phone number (+7)",
                details={"reason": "non_russian_number"}
            )
        
        # Check if Hasura client is properly configured
        if not self.hasura_client.endpoint:
            return EnhancementResult(
                status=EnhancementStatus.FAILED,
                error_message="Hasura endpoint not configured",
                details={"reason": "missing_configuration"}
            )
        
        try:
            logger.info(f"Attempting Rossvyaz enhancement for phone: {output.phone}")
            
            result = await self.hasura_client.find_one_by_phone(output.phone)
            
            if result:
                # Apply enhancements
                enhancements_applied = []
                
                if result.get('operator'):
                    original_provider = output.provider
                    output.provider = result['operator']
                    enhancements_applied.append(f"provider: {original_provider} -> {result['operator']}")
                
                if result.get('regions'):
                    original_region = output.region
                    output.region = result['regions']
                    city = ', '.join(result['regions'])
                    output.city = city
                    enhancements_applied.append(f"regions: {original_region} -> {result['regions']}")
                    enhancements_applied.append(f"city: {output.city}")
                
                if result.get('regioncode'):
                    original_region_code = output.region_code
                    output.region_code = result['regioncode']
                    enhancements_applied.append(f"region_code: {original_region_code} -> {result['regioncode']}")
                
                logger.info(f"Rossvyaz enhancement successful. Applied: {enhancements_applied}")
                
                return EnhancementResult(
                    status=EnhancementStatus.SUCCESS,
                    details={
                        "enhancements_applied": enhancements_applied,
                        "rossvyaz_data_available": True,
                        "operator_found": bool(result.get('operator')),
                        "regions_found": bool(result.get('regions')),
                        "region_code_found": bool(result.get('regioncode'))
                    }
                )
            else:
                logger.warning(f"No Rossvyaz data found for phone: {output.phone}")
                return EnhancementResult(
                    status=EnhancementStatus.FAILED,
                    error_message="No Rossvyaz data found for this phone number",
                    details={
                        "reason": "no_data_in_rossvyaz",
                        "phone": output.phone,
                        "note": "Phone exists but no matching data in Rossvyaz database"
                    }
                )
            
        except Exception as e:
            error_msg = f"Rossvyaz enhancement failed: {str(e)}"
            logger.error(f"{error_msg} for phone: {output.phone}")
            
            # Classify the type of error for better reporting
            error_type = "unknown_error"
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                error_type = "connection_error"
            elif "invalid phone number" in str(e).lower():
                error_type = "invalid_phone_format"
            elif "hasura" in str(e).lower():
                error_type = "hasura_error"
            
            return EnhancementResult(
                status=EnhancementStatus.FAILED,
                error_message=error_msg,
                details={
                    "reason": error_type,
                    "exception_type": type(e).__name__,
                    "phone": output.phone,
                    "hasura_endpoint": self.hasura_client.endpoint,
                    "hasura_configured": bool(self.hasura_client.endpoint)
                }
            )