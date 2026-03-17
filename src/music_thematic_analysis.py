"""
12-Category Multi-Label Classification with Intensity Scoring (0-10)
Genealogical analysis of ideas from biblical worldview
COMPLETELY REWRITTEN - Proper Genius API Implementation
"""

import pandas as pd
import requests
import json
import os
import time
import matplotlib.pyplot as plt
from typing import List, Tuple, Optional
import hashlib
from bs4 import BeautifulSoup
import re

# ============================================================================
# CONFIGURATION
# ============================================================================
CONFIG = {
    'CACHE_DIR': "cache_extended/",
    'RESULTS_DIR': "results_extended/",
    'PLOTS_DIR': "results_extended/plots/",
    'LYRICS_CACHE': "cache_extended/lyrics/",
    'LLM_CACHE': "cache_extended/llm_analysis_12cat/",

    # Model Configuration
    'OLLAMA_MODEL': "qwen3:8b",

    # Genius API
    'GENIUS_ACCESS_TOKEN': "dDcA4XdZ9GQrObnsOSOCQrWvtIgOZY8yzAKNXSQ0YrNUPh_dwKxgeVNPWPsvsLrN",
    'GENIUS_API_BASE': "https://api.genius.com",

    'MAX_LYRICS_LENGTH': 3000,
    'REQUEST_DELAY': 0.5,
}

# Create directories
for dir_path in [CONFIG['CACHE_DIR'], CONFIG['RESULTS_DIR'], CONFIG['PLOTS_DIR'],
                 CONFIG['LYRICS_CACHE'], CONFIG['LLM_CACHE']]:
    os.makedirs(dir_path, exist_ok=True)


# ============================================================================
# 12-CATEGORY THEMATIC FRAMEWORK
# ============================================================================

THEME_CATEGORIES = {
    # MEANING & PURPOSE (4 categories)
    'Faith_Transcendence': {
        'domain': 'Meaning & Purpose',
        'definition': 'Religious content, spirituality, seeking meaning beyond self, divine connection',
        'biblical_lens': 'Ecclesiastes 3:11 - eternity in human hearts; John 4:23-24 - worship in spirit and truth',
        'indicators': [
            'Explicit God/Jesus/Holy Spirit references (Trinitarian)',
            'Prayer, worship, biblical spiritual seeking',
            'Eternal perspective, heaven/hell',
            'Divine purpose, calling, vocation',
            'Vague spirituality, universe, energy, karma (score lower)', # NEW
            'Religious practices, church, sacraments'
        ]
    },

    'Nihilism_Despair': {
        'domain': 'Meaning & Purpose',
        'definition': 'Emptiness, meaninglessness, suicide ideation, existential void',
        'biblical_lens': 'Ecclesiastes 1:2 - vanity under the sun without God; Romans 1:28 - debased mind',
        'indicators': [
            'Life is meaningless, pointless',
            'Suicide ideation or glorification',
            'Nothing matters, existential dread',
            'Darkness without hope',
            'Apathy, numbness',
            'Death wish, wanting to disappear'
        ]
    },

    'Materialism': {
        'domain': 'Meaning & Purpose',
        'definition': 'Wealth, status, possessions, success as ultimate purpose',
        'biblical_lens': '1 Tim 6:10 - love of money root of evil; Matt 6:19-21 - treasures in heaven',
        'indicators': [
            'Money, wealth, getting rich',
            'Luxury brands, expensive items',
            'Status symbols (cars, jewelry)',
            'Flexing, showing off wealth',
            'Hustle culture, grind',
            'Success defined by material gain'
        ]
    },

    'Hedonism': {
        'domain': 'Meaning & Purpose',
        'definition': 'Pleasure-seeking, partying, drugs, sex, living for the moment',
        'biblical_lens': 'Gal 5:19-21 - works of flesh; Eph 5:18 - not drunk with wine; Titus 2:12 - self-control',
        'indicators': [
            'Partying, clubbing, getting lit',
            'Drug use (weed, pills, cocaine)',
            'Getting drunk, binge drinking',
            'Sexual pleasure without commitment',
            'YOLO, live for today',
            'Escapism, numbing pain'
        ]
    },

    # SELF & IDENTITY (3 categories)
    'Self_Empowerment': {
        'domain': 'Self & Identity',
        'definition': 'Individualistic self-sufficiency and personal empowerment without reference to God or community—the belief that personal strength alone is sufficient',
        'clarification': 'Score HIGH when independence is absolute; score LOWER when self-confidence acknowledges interdependence or external sources of strength',
        'biblical_lens': 'Prov 3:5-6 - lean not on own understanding vs. self-reliance; Phil 4:13 - strength in Christ',
        'indicators': [
            'I am enough, self-made',
            'Independent, need no one',
            'Self-confidence, personal power',
            'Overcoming through self',
            'You can be anything',
            'Believe in yourself'
        ]
    },

    'Authenticity_Vulnerability': {
        'domain': 'Self & Identity',
        'definition': 'Being real, showing weakness, genuine self-expression, emotional honesty',
        'key_distinction': 'Must involve admission of weakness, pain, or imperfection—not just emotional expression generally',
        'biblical_lens': '2 Cor 12:9-10 - strength in weakness; James 5:16 - confess to one another',
        'indicators': [
            'Being real, not fake',
            'Showing pain, struggles',
            'Mental health honesty',
            'Removing masks',
            'Genuine emotions',
            'Admitting weakness'
        ]
    },

    'Isolation_Alienation': {
        'domain': 'Self & Identity',
        'definition': 'Loneliness, disconnection, not belonging, mental health struggles',
        'biblical_lens': 'Gen 2:18 - not good to be alone; Ps 68:6 - God sets lonely in families',
        'indicators': [
            'Feeling alone, isolated',
            'Dont belong anywhere',
            'Social anxiety, disconnection',
            'Depression, mental illness',
            'Nobody understands me',
            'Alienation from society'
        ]
    },

    # RELATIONSHIPS (2 categories)
    'Love_Connection': {
        'domain': 'Relationships',
        'definition': 'Romantic and relational love in all forms—from casual attraction to covenant commitment, including longing, desire, heartbreak, and devotion',
        'clarification': 'Includes both fleeting romance and lifelong commitment; focuses on emotional/relational content, not moral evaluation of the relationship type',
        'biblical_lens': 'Song of Songs - beauty of romantic love; 1 Cor 13 - nature of love; Gen 2:24 - leaving and cleaving',
        'indicators': [
            'Falling in love, romance',
            'Dating, relationships',
            'Physical attraction, desire',
            'Breakups, heartbreak',
            'Commitment, devotion',
            'Sexual intimacy (casual or married)'
        ]
    },

    'Conflict_Aggression': {
        'domain': 'Relationships',
        'definition': 'Interpersonal violence, betrayal, broken relationships, anger at others',
        'clarification': 'Target is a specific person or relationship, not institutions or abstract systems',
        'biblical_lens': 'Matt 5:21-22 - anger is murder; Eph 4:26-27 - anger without sin; James 4:1-2 - quarrels from passions',
        'indicators': [
            'Fighting, violence against person',
            'Betrayal, backstabbing',
            'Revenge against someone',
            'Relationship conflict',
            'Hatred toward individual',
            'Toxic relationships'
        ]
    },

    # SOCIAL ORIENTATION (3 categories)
    'Social_Justice_Protest': {
        'domain': 'Social Orientation',
        'definition': 'Systemic critique, political activism, collective responsibility, fighting oppression',
        'biblical_lens': 'Micah 6:8 - do justice, love mercy; Amos 5:24 - justice roll like river; Prov 31:8-9 - speak for oppressed',
        'indicators': [
            'Systemic injustice critique',
            'Racism, inequality',
            'Political activism',
            'Fighting for the oppressed',
            'Social change advocacy',
            'Collective action'
        ]
    },

    'Rebellion_Rage': {
        'domain': 'Social Orientation',
        'definition': 'Anti-authority, destruction, chaos, anger at systems (not interpersonal)',
        'clarification': 'Target is authority structures, government, societal norms—not individual people',
        'biblical_lens': 'Rom 13:1-2 - submit to authorities vs. rebellion; Acts 5:29 - obey God rather than man',
        'indicators': [
            'Anti-establishment, system',
            'Anarchy, chaos',
            'Destroy everything',
            'Rage at authority',
            'Breaking all rules',
            'Nihilistic destruction'
        ]
    },

    'Celebration_Hope': {
        'domain': 'Social Orientation',
        'definition': 'Joy, optimism, gratitude, future aspirations, triumph',
        'biblical_lens': 'Phil 4:4 - rejoice always; Ps 100 - joyful noise; Rom 15:13 - God of hope',
        'indicators': [
            'Joy, celebration',
            'Hope for future',
            'Gratitude, thankfulness',
            'Overcoming adversity',
            'Optimism, positive outlook',
            'Victory, triumph'
        ]
    },
}

# ============================================================================
# ARTIST DATABASE (Same as original)
# ============================================================================

ARTIST_DATABASE = {
    '1960s_1970s': {
        'Rock': ['The Beatles', 'Led Zeppelin', 'Pink Floyd', 'The Rolling Stones',
                 'The Who', 'Jimi Hendrix', 'The Doors', 'Queen', 'Fleetwood Mac',
                 'David Bowie', 'Bob Dylan', 'The Eagles', 'Elton John'],
        'Soul/Funk': ['James Brown', 'Stevie Wonder', 'Marvin Gaye', 'Aretha Franklin',
                      'Curtis Mayfield', 'Sly and the Family Stone', 'Isaac Hayes'],
        'Country/Folk': ['Johnny Cash', 'Dolly Parton', 'Willie Nelson', 'John Denver',
                         'Joni Mitchell', 'Simon & Garfunkel'],
        'Pop': ['The Jackson 5', 'Diana Ross', 'Bee Gees', 'ABBA']
    },

    '1980s': {
        'Rock/Alternative': ['U2', 'Bruce Springsteen', 'AC/DC', "Guns N' Roses",
                            'The Police', 'R.E.M.', 'The Smiths', 'The Cure', 'Def Leppard'],
        'Pop': ['Michael Jackson', 'Madonna', 'Prince', 'Whitney Houston',
                'George Michael', 'Cyndi Lauper'],
        'Hip-Hop': ['Run-DMC', 'Grandmaster Flash', 'Public Enemy', 'N.W.A',
                   'LL Cool J', 'Beastie Boys'],
        'Country': ['George Strait', 'Randy Travis', 'Reba McEntire']
    },

    '1990s': {
        'Rock/Alternative': ['Nirvana', 'Pearl Jam', 'Radiohead', 'Oasis', 'Red Hot Chili Peppers',
                            'Green Day', 'Foo Fighters', 'Soundgarden', 'The Smashing Pumpkins'],
        'Hip-Hop': ['Tupac Shakur', 'The Notorious B.I.G.', 'Wu-Tang Clan', 'Nas',
                   'Dr. Dre', 'Snoop Dogg', 'Jay-Z', 'OutKast', 'Lauryn Hill', 'A Tribe Called Quest'],
        'Pop': ['Britney Spears', 'Backstreet Boys', '*NSYNC', 'Spice Girls',
                'Mariah Carey', 'Celine Dion', 'TLC', 'Destiny\'s Child'],
        'Country': ['Garth Brooks', 'Shania Twain', 'Brooks & Dunn', 'Alan Jackson']
    },

    '2000s': {
        'Rock/Alternative': ['Linkin Park', 'Coldplay', 'The Killers', 'Arctic Monkeys',
                            'Muse', 'The White Stripes', 'My Chemical Romance'],
        'Hip-Hop': ['Eminem', '50 Cent', 'Kanye West', 'Lil Wayne', 'T.I.', 'Nelly'],
        'Pop/R&B': ['Beyoncé', 'Rihanna', 'Justin Timberlake', 'Usher', 'Alicia Keys',
                    'Kelly Clarkson', 'Lady Gaga', 'Katy Perry', 'Amy Winehouse'],
        'Country': ['Carrie Underwood', 'Keith Urban', 'Brad Paisley', 'Tim McGraw']
    },

    '2010s_2020s': {
        'Hip-Hop/Rap': ['Drake', 'Kendrick Lamar', 'J. Cole', 'Travis Scott', 'Future',
                        'Post Malone', 'Migos', 'Lil Uzi Vert', 'Cardi B', 'Megan Thee Stallion'],
        'Pop': ['Taylor Swift', 'Ariana Grande', 'Billie Eilish', 'The Weeknd',
                'Ed Sheeran', 'Dua Lipa', 'Harry Styles', 'Olivia Rodrigo'],
        'R&B': ['Frank Ocean', 'SZA', 'H.E.R.', 'The Weeknd', 'Khalid', 'Summer Walker'],
        'Alternative': ['Tame Impala', 'Twenty One Pilots', 'Imagine Dragons']
    }
}

# ============================================================================
# GENIUS API CLIENT
# ============================================================================

class GeniusClient:
    """Handles all Genius API interactions"""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = CONFIG['GENIUS_API_BASE']
        self.headers = {'Authorization': f'Bearer {access_token}'}
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def _make_request(self, endpoint: str, params: dict = None) -> dict:
        """Make a request to the Genius API"""
        try:
            url = f"{self.base_url}{endpoint}"
            response = self.session.get(url, params=params, timeout=10)
            time.sleep(CONFIG['REQUEST_DELAY'])
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"  ⚠️  API Error {response.status_code}: {endpoint}")
                return None
        except Exception as e:
            print(f"  ⚠️  Request failed: {e}")
            return None
    
    def search_artist(self, artist_name: str) -> Optional[int]:
        """Search for an artist and return their ID"""
        data = self._make_request('/search', params={'q': artist_name})
        
        if not data or 'response' not in data:
            return None
        
        # Look for the artist in search results
        hits = data['response']['hits']
        for hit in hits:
            if 'result' in hit:
                result = hit['result']
                if 'primary_artist' in result:
                    artist = result['primary_artist']
                    # Check if the artist name matches (case-insensitive)
                    if artist['name'].lower() == artist_name.lower():
                        return artist['id']
                    # Also check for partial matches
                    if artist_name.lower() in artist['name'].lower():
                        return artist['id']
        
        # If no exact match, return the first primary artist
        if hits and 'result' in hits[0] and 'primary_artist' in hits[0]['result']:
            return hits[0]['result']['primary_artist']['id']
        
        return None
    
    def get_artist_songs(self, artist_id: int, max_songs: int = 20) -> List[dict]:
        """Get an artist's songs"""
        songs = []
        page = 1
        per_page = 50  # Max allowed by API
        
        while len(songs) < max_songs:
            data = self._make_request(
                f'/artists/{artist_id}/songs',
                params={
                    'per_page': per_page,
                    'page': page,
                    'sort': 'popularity'
                }
            )
            
            if not data or 'response' not in data:
                break
            
            page_songs = data['response']['songs']
            
            if not page_songs:
                break
            
            # Filter out non-song results (e.g., albums, track lists)
            for song in page_songs:
                # Only include if this artist is the primary artist
                if song.get('primary_artist', {}).get('id') == artist_id:
                    songs.append(song)
                    if len(songs) >= max_songs:
                        break
            
            page += 1
            
            # If we got less than per_page results, we've reached the end
            if len(page_songs) < per_page:
                break
        
        return songs[:max_songs]
    
    def get_song_lyrics(self, song_url: str) -> Optional[str]:
        """Scrape lyrics from a Genius song page"""
        try:
            response = requests.get(song_url, timeout=10)
            time.sleep(CONFIG['REQUEST_DELAY'])
            
            if response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Genius uses various div containers for lyrics
            # Try multiple selectors
            lyrics_divs = soup.find_all('div', {'data-lyrics-container': 'true'})
            
            if not lyrics_divs:
                # Try alternative selector
                lyrics_divs = soup.find_all('div', class_=re.compile(r'Lyrics__Container'))
            
            if not lyrics_divs:
                return None
            
            # Extract text from all lyrics containers
            lyrics_parts = []
            for div in lyrics_divs:
                # Get text and clean it up
                text = div.get_text(separator='\n', strip=True)
                lyrics_parts.append(text)
            
            lyrics = '\n\n'.join(lyrics_parts)
            
            # Clean up the lyrics
            lyrics = re.sub(r'\[.*?\]', '', lyrics)  # Remove [Verse], [Chorus], etc.
            lyrics = re.sub(r'\n{3,}', '\n\n', lyrics)  # Remove excessive newlines
            lyrics = lyrics.strip()
            
            return lyrics if lyrics else None
            
        except Exception as e:
            print(f"  ⚠️  Lyrics scraping failed: {e}")
            return None

# ============================================================================
# LYRICS CACHE MANAGER
# ============================================================================

class LyricsCache:
    """Manages caching of lyrics"""
    
    def __init__(self, cache_dir: str):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    def _get_cache_path(self, artist: str, song_title: str) -> str:
        """Generate cache file path"""
        key = f"{artist}_{song_title}".lower()
        key = re.sub(r'[^\w\s-]', '', key)
        key = re.sub(r'[-\s]+', '_', key)
        hash_key = hashlib.md5(key.encode()).hexdigest()[:8]
        return os.path.join(self.cache_dir, f"{key}_{hash_key}.txt")
    
    def get(self, artist: str, song_title: str) -> Optional[str]:
        """Get lyrics from cache"""
        cache_path = self._get_cache_path(artist, song_title)
        if os.path.exists(cache_path):
            with open(cache_path, 'r', encoding='utf-8') as f:
                return f.read()
        return None
    
    def set(self, artist: str, song_title: str, lyrics: str):
        """Save lyrics to cache"""
        cache_path = self._get_cache_path(artist, song_title)
        with open(cache_path, 'w', encoding='utf-8') as f:
            f.write(lyrics)

# ============================================================================
# LLM ANALYSIS ENGINE
# ============================================================================

class LLMAnalyzer:
    """Handles LLM-based thematic analysis - FIXED for Ollama generate API"""

    def __init__(self, model: str, cache_dir: str):
        self.model = model
        self.base_url = "http://localhost:11434/api/generate"  # FIX 1: Use generate API
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

    def _get_cache_path(self, lyrics: str) -> str:
        """Generate cache file path for analysis"""
        lyrics_hash = hashlib.md5(lyrics.encode()).hexdigest()
        return os.path.join(self.cache_dir, f"analysis_{lyrics_hash}.json")

    def _build_prompt(self, lyrics: str, artist: str, song_title: str) -> str:
        """Build the analysis prompt"""
        # Build category descriptions
        category_descriptions = []
        for cat_name, cat_info in THEME_CATEGORIES.items():
            category_descriptions.append(
                f"- {cat_name}: {cat_info['definition']}"
            )

        categories_text = '\n'.join(category_descriptions)

        prompt = f"""You are analyzing song lyrics for thematic content using a 12-category framework based on a biblical worldview.

Artist: {artist}
Song: {song_title}

LYRICS:
{lyrics[:CONFIG['MAX_LYRICS_LENGTH']]}

ANALYSIS TASK:
For each of the 12 categories below, determine:
1. Whether the theme is present (1) or not (0)
2. If present, the intensity level (0-10, where 0=absent, 10=dominant theme)

CATEGORIES:
{categories_text}

INSTRUCTIONS:
- Analyze the lyrics carefully for each theme
- A score of 0 means the theme is completely absent
- Scores 1-3: Minor presence, brief mention
- Scores 4-6: Moderate presence, recurring theme  
- Scores 7-10: Major presence, dominant or central theme
- Multiple themes can be present simultaneously
- Be precise and evidence-based

Framework Note:
This classification system analyzes ideas through biblical anthropology:
- Humans as worshipers (always oriented toward ultimate meaning)
- Made for relationship (vertical with God, horizontal with others)
- Living in God's world (requiring moral evaluation of cultural liturgies)

RESPOND IN THIS EXACT JSON FORMAT (no additional text):
{{
  "Faith_Transcendence": {{"present": 0, "intensity": 0}},
  "Nihilism_Despair": {{"present": 0, "intensity": 0}},
  "Materialism": {{"present": 0, "intensity": 0}},
  "Hedonism": {{"present": 0, "intensity": 0}},
  "Self_Empowerment": {{"present": 0, "intensity": 0}},
  "Authenticity_Vulnerability": {{"present": 0, "intensity": 0}},
  "Isolation_Alienation": {{"present": 0, "intensity": 0}},
  "Love_Connection": {{"present": 0, "intensity": 0}},
  "Conflict_Aggression": {{"present": 0, "intensity": 0}},
  "Social_Justice_Protest": {{"present": 0, "intensity": 0}},
  "Rebellion_Rage": {{"present": 0, "intensity": 0}},
  "Celebration_Hope": {{"present": 0, "intensity": 0}}
}}

Respond ONLY with the JSON, no additional text."""

        return prompt

    def analyze_lyrics(self, lyrics: str, artist: str, song_title: str) -> dict:
        """Analyze lyrics using LLM"""
        # Check cache first
        cache_path = self._get_cache_path(lyrics)
        if os.path.exists(cache_path):
            with open(cache_path, 'r') as f:
                return json.load(f)

        # Build prompt
        prompt = self._build_prompt(lyrics, artist, song_title)

        # Call Ollama API using GENERATE format
        try:
            response = requests.post(
                self.base_url,  # FIX 2: Use self.base_url (not self.api_url)
                json={
                    "model": self.model,  # Use configured model (qwen3:7b)
                    "prompt": prompt,  # FIX 3: Use "prompt" (not "messages")
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "top_p": 0.9,
                        "num_predict": 1500,
                        "repeat_penalty": 1.1
                    }
                },
                timeout=180
            )

            if response.status_code != 200:
                print(f"  ⚠️  LLM API error: {response.status_code}")
                return self._get_empty_analysis()

            # FIX 4: Extract from 'response' field (not 'message')
            content = response.json().get('response', '').strip()

            # Parse JSON from response
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                analysis = json.loads(json_match.group())
            else:
                print("  ⚠️  Failed to parse LLM response")
                return self._get_empty_analysis()

            # Validate and cache
            if self._validate_analysis(analysis):
                with open(cache_path, 'w') as f:
                    json.dump(analysis, f)
                return analysis
            else:
                print("  ⚠️  Invalid analysis format")
                return self._get_empty_analysis()

        except Exception as e:
            print(f"  ⚠️  LLM analysis failed: {e}")
            import traceback
            traceback.print_exc()
            return self._get_empty_analysis()

    def _validate_analysis(self, analysis: dict) -> bool:
        """Validate the analysis structure"""
        required_keys = set(THEME_CATEGORIES.keys())
        if set(analysis.keys()) != required_keys:
            return False

        for cat_data in analysis.values():
            if not isinstance(cat_data, dict):
                return False
            if 'present' not in cat_data or 'intensity' not in cat_data:
                return False
            if not (0 <= cat_data['present'] <= 1):
                return False
            if not (0 <= cat_data['intensity'] <= 10):
                return False

        return True

    def _get_empty_analysis(self) -> dict:
        """Return empty analysis"""
        return {cat: {'present': 0, 'intensity': 0} for cat in THEME_CATEGORIES.keys()}

# ============================================================================
# MAIN ANALYSIS ENGINE
# ============================================================================

class ArtistAnalysisEngine:
    """Main engine coordinating all components"""
    
    def __init__(self, genius_token: str = None, ollama_model: str = None):
        self.genius_token = genius_token or CONFIG['GENIUS_ACCESS_TOKEN']
        self.ollama_model = ollama_model or CONFIG['OLLAMA_MODEL']
        
        # Initialize components
        self.genius = GeniusClient(self.genius_token)
        self.lyrics_cache = LyricsCache(CONFIG['LYRICS_CACHE'])
        self.llm_analyzer = LLMAnalyzer(self.ollama_model, CONFIG['LLM_CACHE'])
    
    def analyze_artist(self, artist_name: str, max_songs: int = 20) -> pd.DataFrame:
        """Analyze all songs by an artist"""
        
        print("\n" + "="*60)
        print(f"Analyzing: {artist_name}")
        print("="*60)
        
        # Step 1: Get artist ID
        print("  Searching for artist...")
        artist_id = self.genius.search_artist(artist_name)
        
        if not artist_id:
            print(f"  ⚠️  Artist not found: {artist_name}")
            return pd.DataFrame()
        
        print(f"  ✓ Found artist ID: {artist_id}")
        
        # Step 2: Get artist's songs
        print(f"  Fetching top {max_songs} songs...")
        songs = self.genius.get_artist_songs(artist_id, max_songs)
        
        if not songs:
            print(f"  ⚠️  No songs found for {artist_name}")
            return pd.DataFrame()
        
        print(f"  ✓ Found {len(songs)} songs")
        
        # Step 3: Analyze each song
        results = []
        
        for i, song in enumerate(songs, 1):
            song_title = song['title']
            song_url = song['url']
            
            print(f"  [{i}/{len(songs)}] {song_title}")
            
            # Get lyrics (cached or fetch)
            lyrics = self.lyrics_cache.get(artist_name, song_title)
            
            if not lyrics:
                print("    - Fetching lyrics...")
                lyrics = self.genius.get_song_lyrics(song_url)
                
                if not lyrics:
                    print("    ⚠️  No lyrics found")
                    continue
                
                self.lyrics_cache.set(artist_name, song_title, lyrics)
            else:
                print("    - Using cached lyrics")
            
            # Analyze lyrics
            print("    - Analyzing themes...")
            analysis = self.llm_analyzer.analyze_lyrics(lyrics, artist_name, song_title)
            
            # Build result row
            row = {
                'artist': artist_name,
                'song_title': song_title,
                'song_url': song_url,
                'lyrics_length': len(lyrics),
            }
            
            # Add category scores
            for cat_name, cat_data in analysis.items():
                row[f'{cat_name}_present'] = cat_data['present']
                row[f'{cat_name}_intensity'] = cat_data['intensity']
            
            results.append(row)
            print("    ✓ Complete")
        
        if not results:
            print("  ⚠️  No songs analyzed successfully")
            return pd.DataFrame()
        
        df = pd.DataFrame(results)
        print(f"\n  ✓ Analyzed {len(results)} songs")
        
        return df
    
    def analyze_era(self, era_name: str, artists_dict: dict, songs_per_artist: int = 20) -> Tuple[pd.DataFrame, dict]:
        """Analyze all artists in an era"""
        
        print("\n" + "="*80)
        print(f"ERA: {era_name}")
        print("="*80)
        
        all_songs = []
        
        for genre, artists in artists_dict.items():
            print(f"\nGenre: {genre}")
            print("-" * 60)
            
            for artist in artists:
                df = self.analyze_artist(artist, max_songs=songs_per_artist)
                
                if not df.empty:
                    df['era'] = era_name
                    df['genre'] = genre
                    all_songs.append(df)
                
                time.sleep(1)  # Be nice to the API
        
        if not all_songs:
            return pd.DataFrame(), {}
        
        era_df = pd.concat(all_songs, ignore_index=True)
        
        # Calculate era summary
        summary = self._calculate_era_summary(era_df, era_name)
        
        return era_df, summary
    
    def _calculate_era_summary(self, df: pd.DataFrame, era_name: str) -> dict:
        """Calculate summary statistics for an era"""
        
        summary = {
            'era': era_name,
            'total_songs': len(df),
            'total_artists': df['artist'].nunique()
        }
        
        # Calculate percentage of songs with each theme present
        for cat_name in THEME_CATEGORIES.keys():
            present_col = f'{cat_name}_present'
            intensity_col = f'{cat_name}_intensity'
            
            if present_col in df.columns:
                pct_present = (df[present_col].sum() / len(df)) * 100
                avg_intensity = df[intensity_col].mean()
                
                summary[f'{cat_name}_percentage'] = pct_present
                summary[f'{cat_name}_avg_intensity'] = avg_intensity
        
        return summary

# ============================================================================
# VISUALIZATION
# ============================================================================

def plot_12_category_trends(era_summaries: List[dict], by_domain: bool = True):
    """Plot thematic trends across eras"""
    
    df = pd.DataFrame(era_summaries)
    
    if by_domain:
        # Plot by domain
        domains = {
            'Meaning & Purpose': ['Faith_Transcendence', 'Nihilism_Despair', 'Materialism', 'Hedonism'],
            'Self & Identity': ['Self_Empowerment', 'Authenticity_Vulnerability', 'Isolation_Alienation'],
            'Relationships': ['Love_Connection', 'Conflict_Aggression'],
            'Social Orientation': ['Social_Justice_Protest', 'Rebellion_Rage', 'Celebration_Hope']
        }
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        axes = axes.flatten()
        
        for idx, (domain_name, categories) in enumerate(domains.items()):
            ax = axes[idx]
            
            for cat in categories:
                col = f'{cat}_percentage'
                if col in df.columns:
                    ax.plot(df['era'], df[col], marker='o', label=cat.replace('_', ' '), linewidth=2)
            
            ax.set_title(f'{domain_name} Domain', fontsize=14, fontweight='bold')
            ax.set_xlabel('Era', fontsize=12)
            ax.set_ylabel('Percentage of Songs (%)', fontsize=12)
            ax.legend(fontsize=9)
            ax.grid(True, alpha=0.3)
            ax.set_ylim(0, 100)
            
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        plt.savefig(os.path.join(CONFIG['PLOTS_DIR'], 'domains_trends.png'), dpi=600, bbox_inches='tight')
        print("  ✓ Saved: domains_trends.png")
    
    else:
        # Plot all categories together
        fig, ax = plt.subplots(figsize=(16, 10))
        
        for cat in THEME_CATEGORIES.keys():
            col = f'{cat}_percentage'
            if col in df.columns:
                ax.plot(df['era'], df[col], marker='o', label=cat.replace('_', ' '), linewidth=2)
        
        ax.set_title('12-Category Thematic Trends Across Eras', fontsize=16, fontweight='bold')
        ax.set_xlabel('Era', fontsize=14)
        ax.set_ylabel('Percentage of Songs (%)', fontsize=14)
        ax.legend(fontsize=10, ncol=2)
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 100)
        
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(os.path.join(CONFIG['PLOTS_DIR'], 'all_categories_trends.png'), dpi=600, bbox_inches='tight')
        print("  ✓ Saved: all_categories_trends.png")
    
    plt.close('all')

# ============================================================================
# HIGH-LEVEL ANALYSIS FUNCTIONS
# ============================================================================

def analyze_all_eras(
    songs_per_artist: int = 20,
    genius_token: str = None,
    ollama_model: str = None
):
    """Analyze all eras in the database"""
    
    print("\n" + "="*80)
    print("CULTURAL LITURGY ANALYSIS")
    print("Biblical Worldview Framework | 12 Categories | 1960s-2025")
    print("="*80)
    print(f"Model: {ollama_model or CONFIG['OLLAMA_MODEL']}")
    print(f"Songs per artist: {songs_per_artist}")
    
    total_artists = sum(
        len(artists)
        for era_data in ARTIST_DATABASE.values()
        for artists in era_data.values()
    )
    print(f"Total artists: {total_artists}")
    print("="*80)
    
    engine = ArtistAnalysisEngine(
        genius_token=genius_token,
        ollama_model=ollama_model
    )
    
    all_era_dfs = []
    era_summaries = []
    
    start_time = time.time()
    
    for era_name, artists_dict in ARTIST_DATABASE.items():
        era_df, era_summary = engine.analyze_era(
            era_name,
            artists_dict,
            songs_per_artist=songs_per_artist
        )
        
        if not era_df.empty:
            all_era_dfs.append(era_df)
            era_summaries.append(era_summary)
        
        # Save intermediate results
        if not era_df.empty:
            era_filename = f"era_{era_name}_songs.csv"
            era_df.to_csv(os.path.join(CONFIG['RESULTS_DIR'], era_filename), index=False)
            print(f"\n  ✓ Saved: {era_filename}")
    
    # Combine all eras
    if all_era_dfs:
        all_songs_df = pd.concat(all_era_dfs, ignore_index=True)
        all_songs_df.to_csv(
            os.path.join(CONFIG['RESULTS_DIR'], 'all_songs_analysis.csv'),
            index=False
        )
        print("\n✓ Saved complete song analysis")
    else:
        all_songs_df = pd.DataFrame()
    
    # Save era summaries
    if era_summaries:
        era_summaries_df = pd.DataFrame(era_summaries)
        era_summaries_df.to_csv(
            os.path.join(CONFIG['RESULTS_DIR'], 'era_summaries.csv'),
            index=False
        )
        print("✓ Saved era summaries")
    else:
        era_summaries_df = pd.DataFrame()
    
    elapsed = time.time() - start_time
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE!")
    print(f"Total time: {elapsed/60:.1f} minutes")
    print(f"Total songs analyzed: {len(all_songs_df)}")
    print("="*80)
    
    # Generate visualizations
    if era_summaries:
        print("\nGenerating visualizations...")
        plot_12_category_trends(era_summaries, by_domain=True)
        print("✓ Visualizations complete")
    
    return all_songs_df, era_summaries_df

def analyze_single_era(
    era_name: str,
    songs_per_artist: int = 20,
    genius_token: str = None,
    ollama_model: str = None
):
    """Analyze a single era"""
    if era_name not in ARTIST_DATABASE:
        print(f"Error: Era '{era_name}' not found")
        print(f"Available eras: {list(ARTIST_DATABASE.keys())}")
        return None, None
    
    engine = ArtistAnalysisEngine(
        genius_token=genius_token,
        ollama_model=ollama_model
    )
    
    era_df, era_summary = engine.analyze_era(
        era_name,
        ARTIST_DATABASE[era_name],
        songs_per_artist=songs_per_artist
    )
    
    return era_df, era_summary

def analyze_single_artist(
    artist_name: str,
    max_songs: int = 30,
    genius_token: str = None,
    ollama_model: str = None
):
    """Analyze a single artist"""
    engine = ArtistAnalysisEngine(
        genius_token=genius_token,
        ollama_model=ollama_model
    )
    
    df = engine.analyze_artist(artist_name, max_songs=max_songs)
    
    if not df.empty:
        # Save results
        filename = f"artist_{artist_name.replace(' ', '_')}.csv"
        filepath = os.path.join(CONFIG['RESULTS_DIR'], filename)
        df.to_csv(filepath, index=False)
        print(f"\n✓ Saved: {filename}")
    
    return df

# ============================================================================
# USAGE EXAMPLES
# ============================================================================

if __name__ == "__main__":
    
    print("\n" + "="*80)
    print("Music Artists Thematic Analysis - 12 Categories")
    print("="*80)
    print("\nBefore running, please set your Genius API token:")
    print("CONFIG['GENIUS_ACCESS_TOKEN'] = 'YOUR_TOKEN_HERE'")
    print("\nGet your token at: https://genius.com/api-clients")
    print("="*80)
    
    # EXAMPLE 1: Analyze single artist
    print("\n" + "="*80)
    print("EXAMPLE 1: Single Artist Analysis")
    print("="*80)
    
    df = analyze_single_artist(
        artist_name="Billie Eilish",
        max_songs=20,
        genius_token=CONFIG['GENIUS_ACCESS_TOKEN'],
        ollama_model=CONFIG['OLLAMA_MODEL']
    )
    
    if not df.empty:
        print("\nSample results:")
        print(df[['artist', 'song_title', 'Nihilism_Despair_intensity', 'Love_Connection_intensity']].head())
    
    # EXAMPLE 2: Analyze single era
    print("\n" + "="*80)
    print("EXAMPLE 2: Single Era Analysis")
    print("="*80)
    
    era_df, era_summary = analyze_single_era(era_name='2010s_2020s', songs_per_artist=20,
        genius_token=CONFIG['GENIUS_ACCESS_TOKEN'], ollama_model=CONFIG['OLLAMA_MODEL'])
    
    # EXAMPLE 3: Full analysis
    print("\n" + "="*80)
    print("EXAMPLE 3: Complete Multi-Era Analysis")
    print("="*80)
    
    all_songs_df, era_summaries_df = analyze_all_eras(
        songs_per_artist=20, genius_token=CONFIG['GENIUS_ACCESS_TOKEN'],
        ollama_model=CONFIG['OLLAMA_MODEL'])
    
    