from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import Optional, List
from datetime import date
from . import models, schemas


def create_song(db: Session, song: schemas.SongCreate) -> models.Song:
    db_song = models.Song(**song.dict())
    db.add(db_song)
    db.commit()
    db.refresh(db_song)
    return db_song


def get_song(db: Session, song_id: int) -> Optional[models.Song]:
    return db.query(models.Song).filter(models.Song.id == song_id).first()


def get_songs(db: Session, skip: int = 0, limit: int = 100) -> List[models.Song]:
    return db.query(models.Song).offset(skip).limit(limit).all()


def update_song(db: Session, song_id: int, song_update: schemas.SongUpdate) -> Optional[models.Song]:
    db_song = db.query(models.Song).filter(models.Song.id == song_id).first()
    if db_song:
        update_data = song_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_song, field, value)
        db.commit()
        db.refresh(db_song)
    return db_song


def delete_song(db: Session, song_id: int) -> bool:
    db_song = db.query(models.Song).filter(models.Song.id == song_id).first()
    if db_song:
        db.delete(db_song)
        db.commit()
        return True
    return False


def search_songs(db: Session, search: schemas.SongSearch) -> List[models.Song]:
    query = db.query(models.Song)
    
    if search.title:
        query = query.filter(models.Song.title.contains(search.title))
    
    if search.artist:
        query = query.filter(models.Song.artist.contains(search.artist))
    
    if search.release_date_from:
        query = query.filter(models.Song.release_date >= search.release_date_from)
    
    if search.release_date_to:
        query = query.filter(models.Song.release_date <= search.release_date_to)
    
    if search.external_link:
        query = query.filter(models.Song.external_link.contains(search.external_link))
    
    if search.lyrics_keyword:
        query = query.join(models.Verse).filter(
            models.Verse.content.contains(search.lyrics_keyword)
        ).distinct()
    
    return query.all()


def create_verses(db: Session, song_id: int, verses: List[schemas.VerseCreate]) -> List[models.Verse]:
    db_verses = []
    for verse in verses:
        db_verse = models.Verse(song_id=song_id, **verse.dict())
        db.add(db_verse)
        db_verses.append(db_verse)
    db.commit()
    return db_verses


def get_song_verses(db: Session, song_id: int, page: int = 1, per_page: int = 5) -> dict:
    query = db.query(models.Verse).filter(models.Verse.song_id == song_id)
    total = query.count()
    
    verses = query.order_by(models.Verse.verse_number)\
                  .offset((page - 1) * per_page)\
                  .limit(per_page)\
                  .all()
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "verses": verses
    }