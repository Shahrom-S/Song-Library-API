from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class Song(Base):
    __tablename__ = "songs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    artist = Column(String, nullable=False, index=True)
    release_date = Column(Date, nullable=True)
    external_link = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    verses = relationship("Verse", back_populates="song", cascade="all, delete-orphan")


class Verse(Base):
    __tablename__ = "verses"
    
    id = Column(Integer, primary_key=True, index=True)
    song_id = Column(Integer, ForeignKey("songs.id"))
    verse_number = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    verse_type = Column(String, nullable=True)  # verse, chorus, bridge, etc.
    
    song = relationship("Song", back_populates="verses")