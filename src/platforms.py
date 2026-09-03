"""
Platform definitions and configurations for Stake monitoring.
Handles separate monitoring systems for Stake.us and Stake.com.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class Platform:
    """Platform configuration object."""
    name: str
    platform_type: str  # "US" or "COM"
    signup_url: str
    signup_text: str
    description: str
    enabled: bool = True
    min_wager: Optional[float] = None


class PlatformManager:
    """Manages all monitored platforms."""
    
    def __init__(self):
        """Initialize platform manager with default platforms."""
        self.platforms: Dict[str, Platform] = {
            "stake_us": Platform(
                name="Stake.us",
                platform_type="US",
                signup_url="https://www.stake.us/?c=selfmade",
                signup_text="SIGNUP HERE",
                description="Stake US - US-focused sweepstakes platform",
                enabled=True,
                min_wager=None
            ),
            "stake_com": Platform(
                name="Stake.com",
                platform_type="COM",
                signup_url="https://www.stake.com/?c=selfmade",
                signup_text="SIGNUP HERE",
                description="Stake.com - International crypto betting platform",
                enabled=True,
                min_wager=None
            )
        }
    
    def get_platform(self, platform_id: str) -> Optional[Platform]:
        """Get platform by ID."""
        return self.platforms.get(platform_id)
    
    def get_all_platforms(self) -> Dict[str, Platform]:
        """Get all registered platforms."""
        return self.platforms
    
    def get_enabled_platforms(self) -> Dict[str, Platform]:
        """Get only enabled platforms."""
        return {k: v for k, v in self.platforms.items() if v.enabled}
    
    def add_platform(self, platform_id: str, platform: Platform) -> None:
        """Add a new platform."""
        self.platforms[platform_id] = platform
    
    def enable_platform(self, platform_id: str) -> None:
        """Enable monitoring for a platform."""
        if platform_id in self.platforms:
            self.platforms[platform_id].enabled = True
    
    def disable_platform(self, platform_id: str) -> None:
        """Disable monitoring for a platform."""
        if platform_id in self.platforms:
            self.platforms[platform_id].enabled = False
    
    def to_dict(self) -> Dict:
        """Export platforms as dictionary."""
        return {
            k: asdict(v) for k, v in self.platforms.items()
        }


# Global platform manager instance
platform_manager = PlatformManager()


def get_platform_by_code(code: str) -> Optional[str]:
    """
    Determine platform type from bonus code pattern.
    
    Args:
        code: Bonus code string
        
    Returns:
        Platform ID or None
    """
    code_upper = code.upper()
    
    # Stake.us indicators
    if any(x in code_upper for x in ["STAKEUS", "STRAFEUS", "WETTEN", "VI"]):
        return "stake_us"
    
    # Stake.com indicators
    if any(x in code_upper for x in ["STAKECOM", "VEGASINSIDER"]):
        return "stake_com"
    
    # Default to None if unable to determine
    return None


def get_platform_signup_url(platform_id: str) -> str:
    """Get signup URL for a platform."""
    platform = platform_manager.get_platform(platform_id)
    return platform.signup_url if platform else ""


def get_platform_name(platform_id: str) -> str:
    """Get friendly name for a platform."""
    platform = platform_manager.get_platform(platform_id)
    return platform.name if platform else "Unknown"
