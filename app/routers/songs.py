from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from .. import crud, schemas, models
from ..dependencies import get_db
from ..services.enrichment import enrichment_service

router = APIRouter(
    prefix="/songs",
    tags=["songs"]
)


@router.post("/", response_model=schemas.Song)
def create_song(
    song: schemas.SongCreate,
    db: Session = Depends(get_db)
):

    # Create the song
    db_song = crud.create_song(db, song)
    
    # Enrich with external data
    enriched_data = enrichment_service.enrich_song_data(song.title, song.artist)
    
    # Update song with enriched data
    if enriched_data["release_date"] or enriched_data["external_link"]:
        update_data = schemas.SongUpdate(
            release_date=enriched_data["release_date"],
            external_link=enriched_data["external_link"]
        )
        db_song = crud.update_song(db, db_song.id, update_data)
    
    # Add lyrics as verses
    if enriched_data["lyrics"]:
        verses = [
            schemas.VerseCreate(
                verse_number=v["verse_number"],
                content=v["content"],
                verse_type=v.get("verse_type")
            )
            for v in enriched_data["lyrics"]
        ]
        crud.create_verses(db, db_song.id, verses)
        db.refresh(db_song)
    
    return db_song


@router.get("/", response_model=List[schemas.Song])
def read_songs(
    skip: int = 0,
    limit: int = Query(default=100, le=100),
    db: Session = Depends(get_db)
):

    songs = crud.get_songs(db, skip=skip, limit=limit)
    return songs


@router.get("/search", response_model=List[schemas.Song])
def search_songs(
    title: Optional[str] = None,
    artist: Optional[str] = None,
    release_date_from: Optional[date] = None,
    release_date_to: Optional[date] = None,
    external_link: Optional[str] = None,
    lyrics_keyword: Optional[str] = None,
    db: Session = Depends(get_db)
):

    search = schemas.SongSearch(
        title=title,
        artist=artist,
        release_date_from=release_date_from,
        release_date_to=release_date_to,
        external_link=external_link,
        lyrics_keyword=lyrics_keyword
    )
    songs = crud.search_songs(db, search)
    return songs


@router.get("/{song_id}", response_model=schemas.Song)
def read_song(
    song_id: int,
    db: Session = Depends(get_db)
):

    db_song = crud.get_song(db, song_id=song_id)
    if db_song is None:
        raise HTTPException(status_code=404, detail="Song not found")
    return db_song


@router.get("/{song_id}/verses", response_model=schemas.PaginatedVerses)
def read_song_verses(
    song_id: int,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db)
):

    db_song = crud.get_song(db, song_id=song_id)
    if db_song is None:
        raise HTTPException(status_code=404, detail="Song not found")
    
    result = crud.get_song_verses(db, song_id, page, per_page)
    return result


@router.put("/{song_id}", response_model=schemas.Song)
def update_song(
    song_id: int,
    song: schemas.SongUpdate,
    db: Session = Depends(get_db)
):

    db_song = crud.update_song(db, song_id, song)
    if db_song is None:
        raise HTTPException(status_code=404, detail="Song not found")
    return db_song


@router.delete("/{song_id}")
def delete_song(
    song_id: int,
    db: Session = Depends(get_db)
):

    success = crud.delete_song(db, song_id)
    if not success:
        raise HTTPException(status_code=404, detail="Song not found")
    return {"message": "Song deleted successfully"}


@router.post("/{song_id}/enrich", response_model=schemas.Song)
def enrich_song(
    song_id: int,
    db: Session = Depends(get_db)
):

    db_song = crud.get_song(db, song_id=song_id)
    if db_song is None:
        raise HTTPException(status_code=404, detail="Song not found")
    
    enriched_data = enrichment_service.enrich_song_data(db_song.title, db_song.artist)
    

    if enriched_data["release_date"] or enriched_data["external_link"]:
        update_data = schemas.SongUpdate(
            release_date=enriched_data["release_date"],
            external_link=enriched_data["external_link"]
        )
        db_song = crud.update_song(db, db_song.id, update_data)
    

    if enriched_data["lyrics"] and not db_song.verses:
        verses = [
            schemas.VerseCreate(
                verse_number=v["verse_number"],
                content=v["content"],
                verse_type=v.get("verse_type")
            )
            for v in enriched_data["lyrics"]
        ]
        crud.create_verses(db, db_song.id, verses)
        db.refresh(db_song)
    
    return db_song


@router.post("/{song_id}/verses", response_model=List[schemas.Verse])
def add_verses_manually(
    song_id: int,
    verses: List[schemas.VerseCreate] = Body(..., example=[
        {
            "verse_number": 1,
            "content": "Is this the real life? Is this just fantasy?",
            "verse_type": "verse"
        },
        {
            "verse_number": 2,
            "content": "Caught in a landslide, no escape from reality",
            "verse_type": "verse"
        }
    ]),
    db: Session = Depends(get_db)
):

    db_song = crud.get_song(db, song_id=song_id)
    if db_song is None:
        raise HTTPException(status_code=404, detail="Song not found")
    
    db_verses = crud.create_verses(db, song_id, verses)
    return db_verses