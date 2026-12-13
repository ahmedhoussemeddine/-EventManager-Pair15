import logging
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Event
from ..schemas import Event as EventSchema
from ..schemas import EventCreate, EventUpdate

logger = logging.getLogger("eventmanager.events")



def filter_events_by_location(events, location):
    """Return events whose location contains the search text."""
    search_text = location.casefold()

    return [
        event
        for event in events
        if search_text in (
            event["location"]
            if isinstance(event, dict)
            else event.location
        ).casefold()
    ]


def filter_events_by_title(events, title):
    """Return events whose title contains the search text."""
    search_text = title.casefold()

    return [
        event
        for event in events
        if search_text in (
            event["title"]
            if isinstance(event, dict)
            else event.title
        ).casefold()
    ]


router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


@router.post(
    "/",
    response_model=EventSchema,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db)
):
    if event.date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Event date cannot be in the past."
        )

    db_event = Event(**event.model_dump())

    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    return db_event


@router.get(
    "/",
    response_model=list[EventSchema]
)
def list_events(
    title: Annotated[str | None, Query()] = None,
    db: Session = Depends(get_db),
    location: Annotated[str | None, Query()] = None,
    inject_error: Annotated[bool, Query()] = False,
):
    if inject_error:
        try:
            raise RuntimeError("Injected error during load simulation")
        except RuntimeError as exc:
            logger.exception("ERROR in GET /events/: %s", exc)
            raise HTTPException(
                status_code=500,
                detail="Simulated internal server error.",
            ) from exc

    query = db.query(Event)

    if title:
        query = query.filter(
            Event.title.ilike(f"%{title}%")
        )

    if location:
        query = query.filter(
            Event.location.ilike(f"%{location}%")
        )

    return query.order_by(Event.date).all()


@router.get(
    "/{event_id}",
    response_model=EventSchema
)
def get_event(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found."
        )

    return event


@router.put(
    "/{event_id}",
    response_model=EventSchema
)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db)
):
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found."
        )

    if event_data.date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Event date cannot be in the past."
        )

    for key, value in event_data.model_dump().items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return event


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found."
        )

    db.delete(event)
    db.commit()