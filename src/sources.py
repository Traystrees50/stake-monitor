"""
Sources configuration loader and manager.
Handles loading and managing all scraping sources for bonus code detection.
"""

import json
from typing import Dict, List, Optional
from pathlib import Path


class Source:
    """Represents a single scraping source."""
    
    def __init__(self, name: str, url: str, platform: str, enabled: bool = True,
                 selectors: Optional[List[str]] = None, patterns: Optional[List[str]] = None):
        """
        Initialize a source.
        
        Args:
            name: Source identifier name
            url: URL to scrape
            platform: 'stake_us' or 'stake_com'
            enabled: Whether to monitor this source
            selectors: CSS selectors for HTML parsing
            patterns: Regex pattern names to use
        """
        self.name = name
        self.url = url
        self.platform = platform
        self.enabled = enabled
        self.selectors = selectors or []
        self.patterns = patterns or []
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'name': self.name,
            'url': self.url,
            'platform': self.platform,
            'enabled': self.enabled,
            'selectors': self.selectors,
            'patterns': self.patterns,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Source':
        """Create from dictionary."""
        return cls(
            name=data['name'],
            url=data['url'],
            platform=data['platform'],
            enabled=data.get('enabled', True),
            selectors=data.get('selectors', []),
            patterns=data.get('patterns', []),
        )


class SourceManager:
    """Manages all scraping sources."""
    
    def __init__(self, config_path: str = 'data/sources.json'):
        """
        Initialize source manager.
        
        Args:
            config_path: Path to sources.json
        """
        self.config_path = Path(config_path)
        self.sources: Dict[str, Source] = {}
        self._initialize_default_sources()
        self.load_from_file()
    
    def _initialize_default_sources(self) -> None:
        """Initialize with default sources if file doesn't exist."""
        default_sources = {
            'wagertalk_stake_com': Source(
                name='WagerTalk - Stake.com',
                url='https://www.wagertalk.com/betting/stake-com/bonus-drop-codes/',
                platform='stake_com',
                selectors=['table td', 'div.code-item'],
                patterns=['STAKECOM', 'VEGASINSIDER'],
            ),
            'thespike_stake_com': Source(
                name='TheSpike.gg - Stake.com',
                url='https://www.thespike.gg/reviews/stake-com/bonus-drop-codes',
                platform='stake_com',
                selectors=['table tbody tr', 'div.bonus-code'],
                patterns=['STAKECOM', 'VI'],
            ),
            'strafe_stake_us': Source(
                name='Strafe - Stake.us',
                url='https://www.strafe.com/esports-betting/reviews/stake-us/bonus-drops/',
                platform='stake_us',
                selectors=['table td', 'div.code-container'],
                patterns=['STAKEUS', 'STRAFEUS'],
            ),
            'jaxon_stake_com': Source(
                name='Jaxon - Stake.com',
                url='https://www.jaxon.gg/gambling/stake-com/bonus-drop-codes/',
                platform='stake_com',
                selectors=['table td', 'span.bonus-code'],
                patterns=['STAKECOM', 'VI'],
            ),
            'thelines_stake_us': Source(
                name='TheLines - Stake.us',
                url='https://www.thelines.com/casino/sweepstakes/stake-us/bonus-drop-codes/',
                platform='stake_us',
                selectors=['table td', 'div.promo-code'],
                patterns=['STAKEUS', 'VI'],
            ),
            'gruelingtruth_stake_us': Source(
                name='Grueling Truth - Stake.us',
                url='https://thegruelingtruth.com/reviews/stake-us/bonus-drops/',
                platform='stake_us',
                selectors=['table td', 'code'],
                patterns=['STAKEUS', 'STRAFEUS'],
            ),
            'vegasinsider_stake_us': Source(
                name='VegasInsider - Stake.us',
                url='https://www.vegasinsider.com/sweepstakes-casinos/stake-us/bonus-drop/',
                platform='stake_us',
                selectors=['table td', 'table tbody tr td:first-child'],
                patterns=['VEGASINSIDER', 'VI'],
            ),
            'wetten_stake_us': Source(
                name='Wetten - Stake.us',
                url='https://wetten.com/us/reviews/stake-us/bonus-drops/',
                platform='stake_us',
                selectors=['table td', 'div.code-display'],
                patterns=['WETTEN', 'VI'],
            ),
            'ballislife_stake_us': Source(
                name='Ball is Life - Stake.us',
                url='https://www.ballislife.com/betting/reviews/stake-us/bonus-drops/',
                platform='stake_us',
                selectors=['table td', 'span.code'],
                patterns=['STAKEUS', 'VI'],
            ),
            'deadspin_stake_us': Source(
                name='Deadspin - Stake.us',
                url='https://deadspin.com/sweepstakes-casinos/reviews/stake-us/bonus-drop-code/',
                platform='stake_us',
                selectors=['table td', 'code'],
                patterns=['STAKEUS', 'VI'],
            ),
            'promoguy_stake_us': Source(
                name='PromoGuy - Stake.us',
                url='https://www.promoguy.us/reviews/stake-us/bonus-drops/',
                platform='stake_us',
                selectors=['table td', 'div.promo-box'],
                patterns=['STAKEUS', 'VI'],
            ),
            'dimers_stake_us': Source(
                name='Dimers - Stake.us',
                url='https://www.dimers.com/sweepstakes-casinos/stake-us/free-spins',
                platform='stake_us',
                selectors=['table td', 'div.offer'],
                patterns=['STAKEUS', 'VI'],
            ),
            'gamechampions_stake_com': Source(
                name='GameChampions - Stake.com',
                url='https://www.gamechampions.com/en/reviews/stake-com/bonus-drop-codes/',
                platform='stake_com',
                selectors=['table td', 'div.bonus-item'],
                patterns=['STAKECOM', 'VI'],
            ),
            'strafe_stake_generic': Source(
                name='Strafe - Stake Generic',
                url='https://www.strafe.com/esports-betting/reviews/stake/bonus-code-drop/',
                platform='stake_com',
                selectors=['table td', 'code'],
                patterns=['STAKECOM', 'STAKEUS', 'VI'],
            ),
        }
        
        self.sources = default_sources
    
    def load_from_file(self) -> None:
        """Load sources from JSON file if it exists."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    data = json.load(f)
                    self.sources = {
                        k: Source.from_dict(v) for k, v in data.items()
                    }
            except Exception as e:
                print(f"Error loading sources from {self.config_path}: {e}")
    
    def save_to_file(self) -> None:
        """Save sources to JSON file."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {k: v.to_dict() for k, v in self.sources.items()}
        
        with open(self.config_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_source(self, source_id: str) -> Optional[Source]:
        """Get a source by ID."""
        return self.sources.get(source_id)
    
    def get_all_sources(self) -> Dict[str, Source]:
        """Get all sources."""
        return self.sources
    
    def get_enabled_sources(self) -> Dict[str, Source]:
        """Get only enabled sources."""
        return {k: v for k, v in self.sources.items() if v.enabled}
    
    def get_sources_by_platform(self, platform: str) -> Dict[str, Source]:
        """Get all sources for a specific platform."""
        return {k: v for k, v in self.sources.items() if v.platform == platform}
    
    def enable_source(self, source_id: str) -> None:
        """Enable a source."""
        if source_id in self.sources:
            self.sources[source_id].enabled = True
    
    def disable_source(self, source_id: str) -> None:
        """Disable a source."""
        if source_id in self.sources:
            self.sources[source_id].enabled = False
    
    def add_source(self, source_id: str, source: Source) -> None:
        """Add a new source."""
        self.sources[source_id] = source
    
    def remove_source(self, source_id: str) -> None:
        """Remove a source."""
        if source_id in self.sources:
            del self.sources[source_id]
    
    def to_dict(self) -> Dict:
        """Export all sources as dictionary."""
        return {k: v.to_dict() for k, v in self.sources.items()}


# Global source manager instance
source_manager = SourceManager()


def get_sources_for_platform(platform: str) -> Dict[str, Source]:
    """
    Get all enabled sources for a platform.
    
    Args:
        platform: 'stake_us' or 'stake_com'
        
    Returns:
        Dictionary of enabled sources
    """
    return {
        k: v for k, v in source_manager.get_sources_by_platform(platform).items()
        if v.enabled
    }
