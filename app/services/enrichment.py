import requests
from typing import Optional, Dict, Any
from datetime import datetime
from ..config import settings
from .scraper import scrape_lyrics
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MusicEnrichmentService:
    def __init__(self):
        self.api_token = settings.music_api_token
        self.base_url = settings.music_api_base_url
        self.headers = {
            "Authorization": f"Bearer {self.api_token}"
        } if self.api_token else {}
        
        if not self.api_token:
            logger.warning("No MUSIC_API_TOKEN found. Enrichment will be skipped.")
        else:
            logger.info(f"Music API configured with base URL: {self.base_url}")
    
    def search_song(self, title: str, artist: str) -> Optional[Dict[str, Any]]:
        """Search for a song using the external API"""
        if not self.api_token:
            logger.warning("No API token configured. Skipping enrichment.")
            return None
        
        try:
            search_query = f"{title} {artist}"
            logger.info(f"Searching for: {search_query}")
            
            response = requests.get(
                f"{self.base_url}/search",
                headers=self.headers,
                params={"q": search_query},
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            hits = data.get("response", {}).get("hits", [])
            
            if hits:
                # Return the first match
                result = hits[0].get("result", {})
                logger.info(f"Found match: {result.get('full_title', 'Unknown')}")
                return result
            else:
                logger.info("No matches found")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
        except Exception as e:
            logger.error(f"Unexpected error searching for song: {e}")
        
        return None
    
    def enrich_song_data(self, title: str, artist: str) -> Dict[str, Any]:
        """Enrich song data with external information"""
        enriched_data = {
            "release_date": None,
            "external_link": None,
            "lyrics": []
        }
        
        song_info = self.search_song(title, artist)
        
        if song_info:
            # Extract release date if available
            release_date_str = song_info.get("release_date_for_display")
            if release_date_str:
                try:
                    enriched_data["release_date"] = datetime.strptime(
                        release_date_str, "%B %d, %Y"
                    ).date()
                    logger.info(f"Found release date: {enriched_data['release_date']}")
                except Exception as e:
                    logger.warning(f"Could not parse release date: {release_date_str}")
            
            # Extract URL
            enriched_data["external_link"] = song_info.get("url")
            if enriched_data["external_link"]:
                logger.info(f"Found URL: {enriched_data['external_link']}")
            
            # Scrape lyrics if URL is available
            if enriched_data["external_link"]:
                logger.info("Attempting to scrape lyrics...")
                enriched_data["lyrics"] = scrape_lyrics(enriched_data["external_link"])
                logger.info(f"Scraped {len(enriched_data['lyrics'])} verses")
        
        return enriched_data


enrichment_service = MusicEnrichmentService()