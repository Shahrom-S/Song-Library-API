from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


class VerseBase(BaseModel):
    verse_number: int
    content: str
    verse_type: Optional[str] = None


class VerseCreate(VerseBase):
    pass


class Verse(VerseBase):
    id: int
    song_id: int
    
    class Config:
        from_attributes = True


class SongBase(BaseModel):
    title: str
    artist: str


class SongCreate(SongBase):
    pass


class SongUpdate(BaseModel):
    title: Optional[str] = None
    artist: Optional[str] = None
    release_date: Optional[date] = None
    external_link: Optional[str] = None


class Song(SongBase):
    id: int
    release_date: Optional[date] = None
    external_link: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    verses: List[Verse] = []
    
    class Config:
        from_attributes = True


class SongSearch(BaseModel):
    title: Optional[str] = None
    artist: Optional[str] = None
    release_date_from: Optional[date] = None
    release_date_to: Optional[date] = None
    external_link: Optional[str] = None
    lyrics_keyword: Optional[str] = None


class PaginatedVerses(BaseModel):
    total: int
    page: int
    per_page: int
    verses: List[Verse]