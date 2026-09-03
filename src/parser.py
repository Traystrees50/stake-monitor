"""
Parser module for extracting and normalizing bonus code data.
Handles code extraction, validation, and structured data generation.
"""

from typing import Dict, Optional, List
from datetime import datetime
import json
from src.regex import (
    extract_codes_from_text,
    extract_amount_from_text,
    detect_platform_from_code,
    normalize_code,
    validate_code,
)
from src.platforms import get_platform_by_code


class BonusCodeParser:
    """Parser for extracting structured bonus code data from text."""
    
    def __init__(self):
        """Initialize parser."""
        self.parsed_codes = []
    
    def parse_text(self, text: str, source: str = "unknown") -> List[Dict]:
        """
        Parse bonus codes from text with full context.
        
        Args:
            text: Raw text to parse
            source: Source URL or name
            
        Returns:
            List of structured code dictionaries
        """
        codes = extract_codes_from_text(text)
        parsed = []
        
        for code in codes:
            parsed_code = self.parse_code(code, source, text)
            if parsed_code:
                parsed.append(parsed_code)
        
        return parsed
    
    def parse_code(self, code: str, source: str = "unknown", context: str = "") -> Optional[Dict]:
        """
        Parse a single bonus code into a structured dictionary.
        
        Args:
            code: Bonus code string
            source: Source URL or name
            context: Full text context (for amount extraction)
            
        Returns:
            Structured code dictionary or None if invalid
        """
        if not validate_code(code):
            return None
        
        normalized_code = normalize_code(code)
        platform = detect_platform_from_code(normalized_code) or "unknown"
        amount_data = extract_amount_from_text(context)
        
        return {
            'code': normalized_code,
            'platform': platform,
            'source': source,
            'amount': amount_data.get('amount') if amount_data else None,
            'currency': amount_data.get('currency') if amount_data else None,
            'timestamp': datetime.utcnow().isoformat(),
            'verified': False,
            'active': True,
            'context': context[:200] if context else None,  # Store first 200 chars
        }
    
    def parse_html_element(self, element_text: str, source: str = "unknown") -> Optional[Dict]:
        """
        Parse bonus code from HTML element text.
        
        Args:
            element_text: Text from HTML element
            source: Source identifier
            
        Returns:
            Parsed code dictionary or None
        """
        return self.parse_text(element_text, source)
    
    def parse_table_row(self, row_data: Dict[str, str], source: str = "unknown") -> Optional[Dict]:
        """
        Parse bonus code from table row data.
        
        Args:
            row_data: Dictionary of table cell values
            source: Source identifier
            
        Returns:
            Parsed code dictionary or None
        """
        # Extract code from row data
        code = None
        context_parts = []
        
        for key, value in row_data.items():
            if value:
                context_parts.append(str(value))
                # Try to find code in this cell
                if not code:
                    codes = extract_codes_from_text(value)
                    if codes:
                        code = codes[0]
        
        if not code:
            return None
        
        # Combine all context for amount extraction
        full_context = " ".join(context_parts)
        
        return self.parse_code(code, source, full_context)
    
    def batch_parse(self, items: List[Dict]) -> List[Dict]:
        """
        Parse multiple items (e.g., from scraper).
        
        Args:
            items: List of items with 'text' or 'code' keys
            
        Returns:
            List of parsed code dictionaries
        """
        parsed = []
        
        for item in items:
            source = item.get('source', 'unknown')
            
            if 'code' in item:
                parsed_code = self.parse_code(item['code'], source, item.get('context', ''))
            else:
                parsed_code = self.parse_text(item.get('text', ''), source)
            
            if isinstance(parsed_code, list):
                parsed.extend(parsed_code)
            elif parsed_code:
                parsed.append(parsed_code)
        
        return parsed
    
    def deduplicate(self, codes: List[Dict]) -> List[Dict]:
        """
        Remove duplicate codes from list.
        
        Args:
            codes: List of parsed code dictionaries
            
        Returns:
            Deduplicated list
        """
        seen = {}
        unique = []
        
        for code_dict in codes:
            code = code_dict['code']
            if code not in seen:
                seen[code] = True
                unique.append(code_dict)
        
        return unique
    
    def to_json(self, code_dict: Dict) -> str:
        """
        Convert parsed code to JSON string.
        
        Args:
            code_dict: Parsed code dictionary
            
        Returns:
            JSON string
        """
        return json.dumps(code_dict, indent=2)


# Global parser instance
parser = BonusCodeParser()


def quick_parse(text: str, source: str = "unknown") -> List[Dict]:
    """
    Quick parse text for bonus codes.
    
    Args:
        text: Text to parse
        source: Source identifier
        
    Returns:
        List of parsed codes
    """
    return parser.parse_text(text, source)
