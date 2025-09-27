import requests
from bs4 import BeautifulSoup, NavigableString
from typing import List, Dict
import re
import logging

logger = logging.getLogger(__name__)


def scrape_lyrics(url: str) -> List[Dict[str, any]]:

    verses = []
    
    try:
        response = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'lxml')
        
        lyrics_containers = soup.find_all('div', {'data-lyrics-container': 'true'})
        
        if not lyrics_containers:
            logger.warning("No lyrics containers found")
            return verses
        
        verse_number = 1
        current_verse_type = "verse"
        current_verse_lines = []
        
        for container in lyrics_containers:
            for element in container.children:
                if isinstance(element, NavigableString):
                    text = str(element).strip()
                    if text:
                        current_verse_lines.append(text)
                elif element.name:
                    element_text = element.get_text(strip=True)

                    if element_text.startswith('[') and element_text.endswith(']'):
                        if current_verse_lines:
                            verse_content = '\n'.join(current_verse_lines)
                            if is_valid_lyrics(verse_content):
                                verses.append({
                                    'verse_number': verse_number,
                                    'content': verse_content[:1000],
                                    'verse_type': current_verse_type
                                })
                                verse_number += 1
                            current_verse_lines = []
                        
                        # Determine new verse type
                        section_name = element_text.lower()
                        if 'chorus' in section_name:
                            current_verse_type = 'chorus'
                        elif 'verse' in section_name:
                            current_verse_type = 'verse'
                        elif 'bridge' in section_name:
                            current_verse_type = 'bridge'
                        elif 'outro' in section_name:
                            current_verse_type = 'outro'
                        elif 'intro' in section_name:
                            current_verse_type = 'intro'
                        elif 'hook' in section_name:
                            current_verse_type = 'hook'
                        elif 'pre-chorus' in section_name:
                            current_verse_type = 'pre-chorus'
                    else:
                        # Regular lyric line
                        text = element_text
                        if text and is_valid_lyrics(text):
                            # Split by line breaks within the element
                            lines = text.split('\n')
                            for line in lines:
                                line = line.strip()
                                if line and is_valid_lyrics(line):
                                    current_verse_lines.append(line)
        
        if current_verse_lines:
            verse_content = '\n'.join(current_verse_lines)
            if is_valid_lyrics(verse_content):
                verses.append({
                    'verse_number': verse_number,
                    'content': verse_content[:1000],
                    'verse_type': current_verse_type
                })
        

        if not verses:
            logger.info("Trying fallback lyrics extraction method")
            for container in lyrics_containers:
                text = container.get_text('\n', strip=True)
                
                sections = re.split(r'\[([^\]]+)\]', text)
                
                for i in range(0, len(sections), 2):
                    if i < len(sections):
                        content = sections[i].strip()
                        if content and is_valid_lyrics(content):
                            verse_type = "verse"
                            if i > 0 and i-1 < len(sections):
                                header = sections[i-1].lower()
                                if 'chorus' in header:
                                    verse_type = 'chorus'
                                elif 'bridge' in header:
                                    verse_type = 'bridge'
                            
                            verses.append({
                                'verse_number': verse_number,
                                'content': content[:1000],
                                'verse_type': verse_type
                            })
                            verse_number += 1
        
        logger.info(f"Scraped {len(verses)} verses from {url}")
        return verses
    
    except Exception as e:
        logger.error(f"Error scraping lyrics from {url}: {e}")
    
    return verses


def is_valid_lyrics(text: str) -> bool:

    if not text or len(text) < 3:
        return False
    
    # List of other elements that come in the page before the actual lyrics
    skip_terms = [
        'contributors', 'translations', 'lyrics ©', 'written by',
        'produced by', 'genius.com', 'embed', 'cancel', 'api',
        'developers', 'advertise', 'privacy policy', 'terms of use',
        'copyright', 'dmca', 'contact us', 'sign up', 'sign in',
        'deutsch', 'türkçe', 'français', 'العربية', 'svenska',
        'فارسی', 'azərbaycan', 'italiano', 'עברית', 'polski',
        'português', 'हिन्दी', 'español', 'srpski', 'українська',
        'русский', 'magyar', '简体中文', 'nederlands'
    ]
    
    text_lower = text.lower()
    
    # Check if it contains skip terms
    for term in skip_terms:
        if term in text_lower:
            return False
    
    # Check if it's mostly non-ASCII characters
    non_ascii_count = sum(1 for c in text if ord(c) > 127)
    if len(text) > 0 and non_ascii_count / len(text) > 0.5:
        return False
    
    # Check if it's a URL
    if 'http://' in text or 'https://' in text or 'www.' in text:
        return False
    
    # Check if it's just numbers or very short
    if text.isdigit() or len(text.split()) < 2:
        return False
    
    # Check if it starts with metadata patterns
    metadata_patterns = [
        r'^\d+\s+Contributors?',
        r'^Read More',
        r'^See .+ Live',
        r'^Get tickets',
        r'^\[.*\]$',  
        r'^.+\sLyrics$'
    ]
    
    for pattern in metadata_patterns:
        if re.match(pattern, text, re.IGNORECASE):
            return False
    
    return True