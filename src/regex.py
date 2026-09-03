"""
Regex patterns for bonus code detection across all platforms.
Patterns are organized by source and platform type.
"""

import re
from typing import Dict, List, Pattern, Optional


class RegexPatterns:
    """Central repository for all regex patterns used in code detection."""
    
    # Stake.us specific patterns
    STAKEUS_PATTERN = re.compile(r'\bSTAKEUS[A-Z0-9]{4,12}\b', re.IGNORECASE)
    STRAFEUS_PATTERN = re.compile(r'\bSTRAFEUS[A-Z0-9]{4,12}\b', re.IGNORECASE)
    
    # Stake.com specific patterns
    STAKECOM_PATTERN = re.compile(r'\bSTAKECOM[A-Z0-9]{4,12}\b', re.IGNORECASE)
    VEGASINSIDER_PATTERN = re.compile(r'\bVEGASINSIDER[A-Z0-9]{4,12}\b', re.IGNORECASE)
    VI_PATTERN = re.compile(r'\bVI[A-Z0-9]{6,10}\b', re.IGNORECASE)
    
    # Generic/Cross-platform patterns
    WETTEN_PATTERN = re.compile(r'\b[A-Z0-9]*W[A-Z0-9]*3TT[A-Z0-9]*3N\b', re.IGNORECASE)
    GENERIC_ALPHANUMERIC = re.compile(r'\b[A-Z]{3,}[0-9]{2,4}\b', re.IGNORECASE)
    
    # Amount patterns (e.g., $50, 50USD, 50 FREE SPINS)
    AMOUNT_PATTERN = re.compile(r'\$?(\d+(?:\.\d{2})?)\s*(USD|EUR|BTC|FREE\s+SPINS|SPINS|BONUS|CREDIT)?', re.IGNORECASE)
    
    # Source indicators
    SOURCE_PATTERNS = {
        'wagertalk': re.compile(r'wagertalk', re.IGNORECASE),
        'thespike': re.compile(r'thespike\.gg', re.IGNORECASE),
        'strafe': re.compile(r'strafe\.com', re.IGNORECASE),
        'jaxon': re.compile(r'jaxon\.gg', re.IGNORECASE),
        'thelines': re.compile(r'thelines\.com', re.IGNORECASE),
        'vegasinsider': re.compile(r'vegasinsider\.com', re.IGNORECASE),
        'wetten': re.compile(r'wetten\.com', re.IGNORECASE),
        'ballislife': re.compile(r'ballislife\.com', re.IGNORECASE),
        'deadspin': re.compile(r'deadspin\.com', re.IGNORECASE),
        'promoguy': re.compile(r'promoguy\.us', re.IGNORECASE),
        'dimers': re.compile(r'dimers\.com', re.IGNORECASE),
        'gamechampions': re.compile(r'gamechampions\.com', re.IGNORECASE),
        'gruelingtruth': re.compile(r'gruelingtruth\.com', re.IGNORECASE),
    }
    
    # Platform-specific pattern groups
    STAKE_US_PATTERNS = [
        STAKEUS_PATTERN,
        STRAFEUS_PATTERN,
        VI_PATTERN,
        WETTEN_PATTERN,
    ]
    
    STAKE_COM_PATTERNS = [
        STAKECOM_PATTERN,
        VEGASINSIDER_PATTERN,
    ]
    
    ALL_PATTERNS = [
        STAKEUS_PATTERN,
        STRAFEUS_PATTERN,
        STAKECOM_PATTERN,
        VEGASINSIDER_PATTERN,
        VI_PATTERN,
        WETTEN_PATTERN,
        GENERIC_ALPHANUMERIC,
    ]


def extract_codes_from_text(text: str, patterns: Optional[List[Pattern]] = None) -> List[str]:
    """
    Extract all bonus codes from text using provided patterns.
    
    Args:
        text: Text to search
        patterns: List of compiled regex patterns (uses all patterns if None)
        
    Returns:
        List of unique codes found
    """
    if patterns is None:
        patterns = RegexPatterns.ALL_PATTERNS
    
    codes = []
    for pattern in patterns:
        matches = pattern.findall(text)
        codes.extend(matches)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_codes = []
    for code in codes:
        code_upper = code.upper()
        if code_upper not in seen:
            seen.add(code_upper)
            unique_codes.append(code)
    
    return unique_codes


def extract_amount_from_text(text: str) -> Optional[Dict[str, str]]:
    """
    Extract bonus amount from text.
    
    Args:
        text: Text to search
        
    Returns:
        Dictionary with 'amount' and 'currency' or None
    """
    match = RegexPatterns.AMOUNT_PATTERN.search(text)
    if match:
        return {
            'amount': match.group(1),
            'currency': match.group(2) or 'USD'
        }
    return None


def get_platform_patterns(platform_id: str) -> List[Pattern]:
    """
    Get regex patterns for a specific platform.
    
    Args:
        platform_id: 'stake_us' or 'stake_com'
        
    Returns:
        List of patterns for that platform
    """
    if platform_id == 'stake_us':
        return RegexPatterns.STAKE_US_PATTERNS
    elif platform_id == 'stake_com':
        return RegexPatterns.STAKE_COM_PATTERNS
    return RegexPatterns.ALL_PATTERNS


def detect_source_from_url(url: str) -> Optional[str]:
    """
    Detect source name from URL.
    
    Args:
        url: Source URL
        
    Returns:
        Source name or None
    """
    for source_name, pattern in RegexPatterns.SOURCE_PATTERNS.items():
        if pattern.search(url):
            return source_name
    return None


def detect_platform_from_code(code: str) -> Optional[str]:
    """
    Detect platform (stake_us or stake_com) from code pattern.
    
    Args:
        code: Bonus code
        
    Returns:
        'stake_us', 'stake_com', or None
    """
    code_upper = code.upper()
    
    # Stake.us indicators
    if any(RegexPatterns.STAKE_US_PATTERNS[i].match(code_upper) 
           for i in range(len(RegexPatterns.STAKE_US_PATTERNS))):
        return 'stake_us'
    
    # Stake.com indicators
    if any(RegexPatterns.STAKE_COM_PATTERNS[i].match(code_upper) 
           for i in range(len(RegexPatterns.STAKE_COM_PATTERNS))):
        return 'stake_com'
    
    return None


def validate_code(code: str) -> bool:
    """
    Validate if a code matches any known pattern.
    
    Args:
        code: Code to validate
        
    Returns:
        True if code matches any pattern
    """
    code_upper = code.upper()
    return any(pattern.match(code_upper) for pattern in RegexPatterns.ALL_PATTERNS)


def normalize_code(code: str) -> str:
    """
    Normalize a bonus code (uppercase, trim whitespace).
    
    Args:
        code: Raw code string
        
    Returns:
        Normalized code
    """
    return code.upper().strip()
