from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_escape_rooms(
    request: Request,
    db: Session,
):

    query = db.query(models.EscapeRooms)

    escape_rooms_all = query.all()
    escape_rooms_all = (
        [new_data.to_dict() for new_data in escape_rooms_all]
        if escape_rooms_all
        else escape_rooms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"escape_rooms_all": escape_rooms_all},
    }
    return res


async def get_escape_rooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EscapeRooms)
    query = query.filter(and_(models.EscapeRooms.id == id))

    escape_rooms_one = query.first()

    escape_rooms_one = (
        (
            escape_rooms_one.to_dict()
            if hasattr(escape_rooms_one, "to_dict")
            else vars(escape_rooms_one)
        )
        if escape_rooms_one
        else escape_rooms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"escape_rooms_one": escape_rooms_one},
    }
    return res


async def post_escape_rooms(
    request: Request,
    db: Session,
    raw_data: schemas.PostEscapeRooms,
):
    theme: str = raw_data.theme
    difficulty: str = raw_data.difficulty
    time_limit_minutes: Union[int, float] = raw_data.time_limit_minutes
    narrative: str = raw_data.narrative
    puzzle_count: Union[int, float] = raw_data.puzzle_count
    hidden_object_count: Union[int, float] = raw_data.hidden_object_count
    is_template: Union[int, float] = raw_data.is_template
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "theme": theme,
        "narrative": narrative,
        "difficulty": difficulty,
        "is_template": is_template,
        "puzzle_count": puzzle_count,
        "created_at_dt": created_at_dt,
        "time_limit_minutes": time_limit_minutes,
        "hidden_object_count": hidden_object_count,
    }
    new_escape_rooms = models.EscapeRooms(**record_to_be_added)
    db.add(new_escape_rooms)
    db.commit()
    db.refresh(new_escape_rooms)
    escape_rooms_inserted_record = new_escape_rooms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"escape_rooms_inserted_record": escape_rooms_inserted_record},
    }
    return res


async def put_escape_rooms_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEscapeRoomsId,
):
    id: str = raw_data.id
    theme: str = raw_data.theme
    difficulty: str = raw_data.difficulty
    time_limit_minutes: Union[int, float] = raw_data.time_limit_minutes
    narrative: str = raw_data.narrative
    puzzle_count: Union[int, float] = raw_data.puzzle_count
    hidden_object_count: Union[int, float] = raw_data.hidden_object_count
    is_template: Union[int, float] = raw_data.is_template
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EscapeRooms)
    query = query.filter(and_(models.EscapeRooms.id == id))
    escape_rooms_edited_record = query.first()

    if escape_rooms_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "narrative": narrative,
            "difficulty": difficulty,
            "is_template": is_template,
            "puzzle_count": puzzle_count,
            "created_at_dt": created_at_dt,
            "time_limit_minutes": time_limit_minutes,
            "hidden_object_count": hidden_object_count,
        }.items():
            setattr(escape_rooms_edited_record, key, value)

        db.commit()

        db.refresh(escape_rooms_edited_record)

        escape_rooms_edited_record = (
            escape_rooms_edited_record.to_dict()
            if hasattr(escape_rooms_edited_record, "to_dict")
            else vars(escape_rooms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"escape_rooms_edited_record": escape_rooms_edited_record},
    }
    return res


async def delete_escape_rooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EscapeRooms)
    query = query.filter(and_(models.EscapeRooms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        escape_rooms_deleted = record_to_delete.to_dict()
    else:
        escape_rooms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"escape_rooms_deleted": escape_rooms_deleted},
    }
    return res


async def get_hint_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.HintRequests)

    hint_requests_all = query.all()
    hint_requests_all = (
        [new_data.to_dict() for new_data in hint_requests_all]
        if hint_requests_all
        else hint_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hint_requests_all": hint_requests_all},
    }
    return res


async def get_hint_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HintRequests)
    query = query.filter(and_(models.HintRequests.id == id))

    hint_requests_one = query.first()

    hint_requests_one = (
        (
            hint_requests_one.to_dict()
            if hasattr(hint_requests_one, "to_dict")
            else vars(hint_requests_one)
        )
        if hint_requests_one
        else hint_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hint_requests_one": hint_requests_one},
    }
    return res


async def post_hint_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostHintRequests,
):
    session_id: Union[int, float] = raw_data.session_id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    user_id: Union[int, float] = raw_data.user_id
    hint_tier: Union[int, float] = raw_data.hint_tier
    points_deducted: Union[int, float] = raw_data.points_deducted
    requested_at_dt: str = convert_to_datetime(raw_data.requested_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "hint_tier": hint_tier,
        "puzzle_id": puzzle_id,
        "session_id": session_id,
        "points_deducted": points_deducted,
        "requested_at_dt": requested_at_dt,
    }
    new_hint_requests = models.HintRequests(**record_to_be_added)
    db.add(new_hint_requests)
    db.commit()
    db.refresh(new_hint_requests)
    hint_requests_inserted_record = new_hint_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hint_requests_inserted_record": hint_requests_inserted_record},
    }
    return res


async def put_hint_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHintRequestsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    user_id: Union[int, float] = raw_data.user_id
    hint_tier: Union[int, float] = raw_data.hint_tier
    points_deducted: Union[int, float] = raw_data.points_deducted
    requested_at_dt: str = convert_to_datetime(raw_data.requested_at_dt)

    query = db.query(models.HintRequests)
    query = query.filter(and_(models.HintRequests.id == id))
    hint_requests_edited_record = query.first()

    if hint_requests_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "hint_tier": hint_tier,
            "puzzle_id": puzzle_id,
            "session_id": session_id,
            "points_deducted": points_deducted,
            "requested_at_dt": requested_at_dt,
        }.items():
            setattr(hint_requests_edited_record, key, value)

        db.commit()

        db.refresh(hint_requests_edited_record)

        hint_requests_edited_record = (
            hint_requests_edited_record.to_dict()
            if hasattr(hint_requests_edited_record, "to_dict")
            else vars(hint_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hint_requests_edited_record": hint_requests_edited_record},
    }
    return res


async def delete_hint_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HintRequests)
    query = query.filter(and_(models.HintRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hint_requests_deleted = record_to_delete.to_dict()
    else:
        hint_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hint_requests_deleted": hint_requests_deleted},
    }
    return res


async def get_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    room_id: Union[int, float] = raw_data.room_id
    host_user_id: Union[int, float] = raw_data.host_user_id
    room_code: str = raw_data.room_code
    status: str = raw_data.status
    time_remaining_seconds: Union[int, float] = raw_data.time_remaining_seconds
    hints_used_total: Union[int, float] = raw_data.hints_used_total
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "room_id": room_id,
        "room_code": room_code,
        "ended_at_dt": ended_at_dt,
        "host_user_id": host_user_id,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
        "hints_used_total": hints_used_total,
        "time_remaining_seconds": time_remaining_seconds,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: str = raw_data.id
    room_id: Union[int, float] = raw_data.room_id
    host_user_id: Union[int, float] = raw_data.host_user_id
    room_code: str = raw_data.room_code
    status: str = raw_data.status
    time_remaining_seconds: Union[int, float] = raw_data.time_remaining_seconds
    hints_used_total: Union[int, float] = raw_data.hints_used_total
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "room_id": room_id,
            "room_code": room_code,
            "ended_at_dt": ended_at_dt,
            "host_user_id": host_user_id,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
            "hints_used_total": hints_used_total,
            "time_remaining_seconds": time_remaining_seconds,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res


async def get_puzzles(
    request: Request,
    db: Session,
):

    query = db.query(models.Puzzles)

    puzzles_all = query.all()
    puzzles_all = (
        [new_data.to_dict() for new_data in puzzles_all] if puzzles_all else puzzles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_all": puzzles_all},
    }
    return res


async def get_puzzles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Puzzles)
    query = query.filter(and_(models.Puzzles.id == id))

    puzzles_one = query.first()

    puzzles_one = (
        (
            puzzles_one.to_dict()
            if hasattr(puzzles_one, "to_dict")
            else vars(puzzles_one)
        )
        if puzzles_one
        else puzzles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_one": puzzles_one},
    }
    return res


async def post_puzzles(
    request: Request,
    db: Session,
    raw_data: schemas.PostPuzzles,
):
    room_id: Union[int, float] = raw_data.room_id
    puzzle_type: str = raw_data.puzzle_type
    question_text: str = raw_data.question_text
    answer: str = raw_data.answer
    hint_1: str = raw_data.hint_1
    hint_2: str = raw_data.hint_2
    hint_3: str = raw_data.hint_3
    order_index: Union[int, float] = raw_data.order_index
    points_value: Union[int, float] = raw_data.points_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "answer": answer,
        "hint_1": hint_1,
        "hint_2": hint_2,
        "hint_3": hint_3,
        "room_id": room_id,
        "order_index": order_index,
        "puzzle_type": puzzle_type,
        "points_value": points_value,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
    }
    new_puzzles = models.Puzzles(**record_to_be_added)
    db.add(new_puzzles)
    db.commit()
    db.refresh(new_puzzles)
    puzzles_inserted_record = new_puzzles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_inserted_record": puzzles_inserted_record},
    }
    return res


async def put_puzzles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPuzzlesId,
):
    id: str = raw_data.id
    room_id: Union[int, float] = raw_data.room_id
    puzzle_type: str = raw_data.puzzle_type
    question_text: str = raw_data.question_text
    answer: str = raw_data.answer
    hint_1: str = raw_data.hint_1
    hint_2: str = raw_data.hint_2
    hint_3: str = raw_data.hint_3
    order_index: Union[int, float] = raw_data.order_index
    points_value: Union[int, float] = raw_data.points_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Puzzles)
    query = query.filter(and_(models.Puzzles.id == id))
    puzzles_edited_record = query.first()

    if puzzles_edited_record:
        for key, value in {
            "id": id,
            "answer": answer,
            "hint_1": hint_1,
            "hint_2": hint_2,
            "hint_3": hint_3,
            "room_id": room_id,
            "order_index": order_index,
            "puzzle_type": puzzle_type,
            "points_value": points_value,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
        }.items():
            setattr(puzzles_edited_record, key, value)

        db.commit()

        db.refresh(puzzles_edited_record)

        puzzles_edited_record = (
            puzzles_edited_record.to_dict()
            if hasattr(puzzles_edited_record, "to_dict")
            else vars(puzzles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_edited_record": puzzles_edited_record},
    }
    return res


async def delete_puzzles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Puzzles)
    query = query.filter(and_(models.Puzzles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        puzzles_deleted = record_to_delete.to_dict()
    else:
        puzzles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_deleted": puzzles_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_found_objects(
    request: Request,
    db: Session,
):

    query = db.query(models.FoundObjects)

    found_objects_all = query.all()
    found_objects_all = (
        [new_data.to_dict() for new_data in found_objects_all]
        if found_objects_all
        else found_objects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"found_objects_all": found_objects_all},
    }
    return res


async def get_found_objects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FoundObjects)
    query = query.filter(and_(models.FoundObjects.id == id))

    found_objects_one = query.first()

    found_objects_one = (
        (
            found_objects_one.to_dict()
            if hasattr(found_objects_one, "to_dict")
            else vars(found_objects_one)
        )
        if found_objects_one
        else found_objects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"found_objects_one": found_objects_one},
    }
    return res


async def post_found_objects(
    request: Request,
    db: Session,
    raw_data: schemas.PostFoundObjects,
):
    session_id: Union[int, float] = raw_data.session_id
    hidden_object_id: Union[int, float] = raw_data.hidden_object_id
    found_by_user_id: Union[int, float] = raw_data.found_by_user_id
    found_at_dt: str = convert_to_datetime(raw_data.found_at_dt)

    record_to_be_added = {
        "session_id": session_id,
        "found_at_dt": found_at_dt,
        "found_by_user_id": found_by_user_id,
        "hidden_object_id": hidden_object_id,
    }
    new_found_objects = models.FoundObjects(**record_to_be_added)
    db.add(new_found_objects)
    db.commit()
    db.refresh(new_found_objects)
    found_objects_inserted_record = new_found_objects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"found_objects_inserted_record": found_objects_inserted_record},
    }
    return res


async def put_found_objects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFoundObjectsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    hidden_object_id: Union[int, float] = raw_data.hidden_object_id
    found_by_user_id: Union[int, float] = raw_data.found_by_user_id
    found_at_dt: str = convert_to_datetime(raw_data.found_at_dt)

    query = db.query(models.FoundObjects)
    query = query.filter(and_(models.FoundObjects.id == id))
    found_objects_edited_record = query.first()

    if found_objects_edited_record:
        for key, value in {
            "id": id,
            "session_id": session_id,
            "found_at_dt": found_at_dt,
            "found_by_user_id": found_by_user_id,
            "hidden_object_id": hidden_object_id,
        }.items():
            setattr(found_objects_edited_record, key, value)

        db.commit()

        db.refresh(found_objects_edited_record)

        found_objects_edited_record = (
            found_objects_edited_record.to_dict()
            if hasattr(found_objects_edited_record, "to_dict")
            else vars(found_objects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"found_objects_edited_record": found_objects_edited_record},
    }
    return res


async def delete_found_objects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FoundObjects)
    query = query.filter(and_(models.FoundObjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        found_objects_deleted = record_to_delete.to_dict()
    else:
        found_objects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"found_objects_deleted": found_objects_deleted},
    }
    return res


async def get_session_players(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionPlayers)

    session_players_all = query.all()
    session_players_all = (
        [new_data.to_dict() for new_data in session_players_all]
        if session_players_all
        else session_players_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_players_all": session_players_all},
    }
    return res


async def get_session_players_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionPlayers)
    query = query.filter(and_(models.SessionPlayers.id == id))

    session_players_one = query.first()

    session_players_one = (
        (
            session_players_one.to_dict()
            if hasattr(session_players_one, "to_dict")
            else vars(session_players_one)
        )
        if session_players_one
        else session_players_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_players_one": session_players_one},
    }
    return res


async def post_session_players(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionPlayers,
):
    session_id: Union[int, float] = raw_data.session_id
    user_id: Union[int, float] = raw_data.user_id
    guest_display_name: str = raw_data.guest_display_name
    role: str = raw_data.role
    final_score: Union[int, float] = raw_data.final_score
    hints_used: Union[int, float] = raw_data.hints_used
    puzzles_solved: Union[int, float] = raw_data.puzzles_solved
    star_rating: Union[int, float] = raw_data.star_rating
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "hints_used": hints_used,
        "session_id": session_id,
        "final_score": final_score,
        "star_rating": star_rating,
        "joined_at_dt": joined_at_dt,
        "puzzles_solved": puzzles_solved,
        "guest_display_name": guest_display_name,
    }
    new_session_players = models.SessionPlayers(**record_to_be_added)
    db.add(new_session_players)
    db.commit()
    db.refresh(new_session_players)
    session_players_inserted_record = new_session_players.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_players_inserted_record": session_players_inserted_record},
    }
    return res


async def put_session_players_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionPlayersId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    user_id: Union[int, float] = raw_data.user_id
    guest_display_name: str = raw_data.guest_display_name
    role: str = raw_data.role
    final_score: Union[int, float] = raw_data.final_score
    hints_used: Union[int, float] = raw_data.hints_used
    puzzles_solved: Union[int, float] = raw_data.puzzles_solved
    star_rating: Union[int, float] = raw_data.star_rating
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.SessionPlayers)
    query = query.filter(and_(models.SessionPlayers.id == id))
    session_players_edited_record = query.first()

    if session_players_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "hints_used": hints_used,
            "session_id": session_id,
            "final_score": final_score,
            "star_rating": star_rating,
            "joined_at_dt": joined_at_dt,
            "puzzles_solved": puzzles_solved,
            "guest_display_name": guest_display_name,
        }.items():
            setattr(session_players_edited_record, key, value)

        db.commit()

        db.refresh(session_players_edited_record)

        session_players_edited_record = (
            session_players_edited_record.to_dict()
            if hasattr(session_players_edited_record, "to_dict")
            else vars(session_players_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_players_edited_record": session_players_edited_record},
    }
    return res


async def delete_session_players_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionPlayers)
    query = query.filter(and_(models.SessionPlayers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_players_deleted = record_to_delete.to_dict()
    else:
        session_players_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_players_deleted": session_players_deleted},
    }
    return res


async def get_leaderboard_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardEntries)

    leaderboard_entries_all = query.all()
    leaderboard_entries_all = (
        [new_data.to_dict() for new_data in leaderboard_entries_all]
        if leaderboard_entries_all
        else leaderboard_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_all": leaderboard_entries_all},
    }
    return res


async def get_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    leaderboard_entries_one = query.first()

    leaderboard_entries_one = (
        (
            leaderboard_entries_one.to_dict()
            if hasattr(leaderboard_entries_one, "to_dict")
            else vars(leaderboard_entries_one)
        )
        if leaderboard_entries_one
        else leaderboard_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_one": leaderboard_entries_one},
    }
    return res


async def post_leaderboard_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardEntries,
):
    session_id: Union[int, float] = raw_data.session_id
    user_id: Union[int, float] = raw_data.user_id
    room_id: Union[int, float] = raw_data.room_id
    final_score: Union[int, float] = raw_data.final_score
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    star_rating: Union[int, float] = raw_data.star_rating
    puzzles_solved: Union[int, float] = raw_data.puzzles_solved
    hints_used: Union[int, float] = raw_data.hints_used
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "room_id": room_id,
        "user_id": user_id,
        "hints_used": hints_used,
        "session_id": session_id,
        "final_score": final_score,
        "star_rating": star_rating,
        "puzzles_solved": puzzles_solved,
        "recorded_at_dt": recorded_at_dt,
        "time_taken_seconds": time_taken_seconds,
    }
    new_leaderboard_entries = models.LeaderboardEntries(**record_to_be_added)
    db.add(new_leaderboard_entries)
    db.commit()
    db.refresh(new_leaderboard_entries)
    leaderboard_entries_inserted_record = new_leaderboard_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_inserted_record": leaderboard_entries_inserted_record
        },
    }
    return res


async def put_leaderboard_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardEntriesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    user_id: Union[int, float] = raw_data.user_id
    room_id: Union[int, float] = raw_data.room_id
    final_score: Union[int, float] = raw_data.final_score
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    star_rating: Union[int, float] = raw_data.star_rating
    puzzles_solved: Union[int, float] = raw_data.puzzles_solved
    hints_used: Union[int, float] = raw_data.hints_used
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))
    leaderboard_entries_edited_record = query.first()

    if leaderboard_entries_edited_record:
        for key, value in {
            "id": id,
            "room_id": room_id,
            "user_id": user_id,
            "hints_used": hints_used,
            "session_id": session_id,
            "final_score": final_score,
            "star_rating": star_rating,
            "puzzles_solved": puzzles_solved,
            "recorded_at_dt": recorded_at_dt,
            "time_taken_seconds": time_taken_seconds,
        }.items():
            setattr(leaderboard_entries_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_entries_edited_record)

        leaderboard_entries_edited_record = (
            leaderboard_entries_edited_record.to_dict()
            if hasattr(leaderboard_entries_edited_record, "to_dict")
            else vars(leaderboard_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_edited_record": leaderboard_entries_edited_record
        },
    }
    return res


async def get_user_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.UserBadges)

    user_badges_all = query.all()
    user_badges_all = (
        [new_data.to_dict() for new_data in user_badges_all]
        if user_badges_all
        else user_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_all": user_badges_all},
    }
    return res


async def get_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    user_badges_one = query.first()

    user_badges_one = (
        (
            user_badges_one.to_dict()
            if hasattr(user_badges_one, "to_dict")
            else vars(user_badges_one)
        )
        if user_badges_one
        else user_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_one": user_badges_one},
    }
    return res


async def post_user_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserBadges,
):
    user_id: Union[int, float] = raw_data.user_id
    badge_code: str = raw_data.badge_code
    badge_name: str = raw_data.badge_name
    badge_description: str = raw_data.badge_description
    awarded_at_dt: str = convert_to_datetime(raw_data.awarded_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_code": badge_code,
        "badge_name": badge_name,
        "awarded_at_dt": awarded_at_dt,
        "badge_description": badge_description,
    }
    new_user_badges = models.UserBadges(**record_to_be_added)
    db.add(new_user_badges)
    db.commit()
    db.refresh(new_user_badges)
    user_badges_inserted_record = new_user_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_inserted_record": user_badges_inserted_record},
    }
    return res


async def put_user_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserBadgesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_code: str = raw_data.badge_code
    badge_name: str = raw_data.badge_name
    badge_description: str = raw_data.badge_description
    awarded_at_dt: str = convert_to_datetime(raw_data.awarded_at_dt)

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))
    user_badges_edited_record = query.first()

    if user_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_code": badge_code,
            "badge_name": badge_name,
            "awarded_at_dt": awarded_at_dt,
            "badge_description": badge_description,
        }.items():
            setattr(user_badges_edited_record, key, value)

        db.commit()

        db.refresh(user_badges_edited_record)

        user_badges_edited_record = (
            user_badges_edited_record.to_dict()
            if hasattr(user_badges_edited_record, "to_dict")
            else vars(user_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_edited_record": user_badges_edited_record},
    }
    return res


async def delete_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_badges_deleted = record_to_delete.to_dict()
    else:
        user_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_deleted": user_badges_deleted},
    }
    return res


async def delete_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_entries_deleted = record_to_delete.to_dict()
    else:
        leaderboard_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_deleted": leaderboard_entries_deleted},
    }
    return res


async def get_hidden_objects(
    request: Request,
    db: Session,
):

    query = db.query(models.HiddenObjects)

    hidden_objects_all = query.all()
    hidden_objects_all = (
        [new_data.to_dict() for new_data in hidden_objects_all]
        if hidden_objects_all
        else hidden_objects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hidden_objects_all": hidden_objects_all},
    }
    return res


async def get_hidden_objects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HiddenObjects)
    query = query.filter(and_(models.HiddenObjects.id == id))

    hidden_objects_one = query.first()

    hidden_objects_one = (
        (
            hidden_objects_one.to_dict()
            if hasattr(hidden_objects_one, "to_dict")
            else vars(hidden_objects_one)
        )
        if hidden_objects_one
        else hidden_objects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hidden_objects_one": hidden_objects_one},
    }
    return res


async def post_hidden_objects(
    request: Request,
    db: Session,
    raw_data: schemas.PostHiddenObjects,
):
    room_id: Union[int, float] = raw_data.room_id
    object_name: str = raw_data.object_name
    object_description: str = raw_data.object_description
    location_hint: str = raw_data.location_hint
    points_value: Union[int, float] = raw_data.points_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "room_id": room_id,
        "object_name": object_name,
        "points_value": points_value,
        "created_at_dt": created_at_dt,
        "location_hint": location_hint,
        "object_description": object_description,
    }
    new_hidden_objects = models.HiddenObjects(**record_to_be_added)
    db.add(new_hidden_objects)
    db.commit()
    db.refresh(new_hidden_objects)
    hidden_objects_inserted_record = new_hidden_objects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hidden_objects_inserted_record": hidden_objects_inserted_record},
    }
    return res


async def put_hidden_objects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHiddenObjectsId,
):
    id: str = raw_data.id
    room_id: Union[int, float] = raw_data.room_id
    object_name: str = raw_data.object_name
    object_description: str = raw_data.object_description
    location_hint: str = raw_data.location_hint
    points_value: Union[int, float] = raw_data.points_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HiddenObjects)
    query = query.filter(and_(models.HiddenObjects.id == id))
    hidden_objects_edited_record = query.first()

    if hidden_objects_edited_record:
        for key, value in {
            "id": id,
            "room_id": room_id,
            "object_name": object_name,
            "points_value": points_value,
            "created_at_dt": created_at_dt,
            "location_hint": location_hint,
            "object_description": object_description,
        }.items():
            setattr(hidden_objects_edited_record, key, value)

        db.commit()

        db.refresh(hidden_objects_edited_record)

        hidden_objects_edited_record = (
            hidden_objects_edited_record.to_dict()
            if hasattr(hidden_objects_edited_record, "to_dict")
            else vars(hidden_objects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hidden_objects_edited_record": hidden_objects_edited_record},
    }
    return res


async def delete_hidden_objects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HiddenObjects)
    query = query.filter(and_(models.HiddenObjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hidden_objects_deleted = record_to_delete.to_dict()
    else:
        hidden_objects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hidden_objects_deleted": hidden_objects_deleted},
    }
    return res


async def get_puzzle_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.PuzzleAttempts)

    puzzle_attempts_all = query.all()
    puzzle_attempts_all = (
        [new_data.to_dict() for new_data in puzzle_attempts_all]
        if puzzle_attempts_all
        else puzzle_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_attempts_all": puzzle_attempts_all},
    }
    return res


async def get_puzzle_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PuzzleAttempts)
    query = query.filter(and_(models.PuzzleAttempts.id == id))

    puzzle_attempts_one = query.first()

    puzzle_attempts_one = (
        (
            puzzle_attempts_one.to_dict()
            if hasattr(puzzle_attempts_one, "to_dict")
            else vars(puzzle_attempts_one)
        )
        if puzzle_attempts_one
        else puzzle_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_attempts_one": puzzle_attempts_one},
    }
    return res


async def post_puzzle_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPuzzleAttempts,
):
    session_id: Union[int, float] = raw_data.session_id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    user_id: Union[int, float] = raw_data.user_id
    submitted_answer: str = raw_data.submitted_answer
    is_correct: Union[int, float] = raw_data.is_correct
    points_awarded: Union[int, float] = raw_data.points_awarded
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "puzzle_id": puzzle_id,
        "is_correct": is_correct,
        "session_id": session_id,
        "points_awarded": points_awarded,
        "attempted_at_dt": attempted_at_dt,
        "submitted_answer": submitted_answer,
    }
    new_puzzle_attempts = models.PuzzleAttempts(**record_to_be_added)
    db.add(new_puzzle_attempts)
    db.commit()
    db.refresh(new_puzzle_attempts)
    puzzle_attempts_inserted_record = new_puzzle_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_attempts_inserted_record": puzzle_attempts_inserted_record},
    }
    return res


async def put_puzzle_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPuzzleAttemptsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    user_id: Union[int, float] = raw_data.user_id
    submitted_answer: str = raw_data.submitted_answer
    is_correct: Union[int, float] = raw_data.is_correct
    points_awarded: Union[int, float] = raw_data.points_awarded
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.PuzzleAttempts)
    query = query.filter(and_(models.PuzzleAttempts.id == id))
    puzzle_attempts_edited_record = query.first()

    if puzzle_attempts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "puzzle_id": puzzle_id,
            "is_correct": is_correct,
            "session_id": session_id,
            "points_awarded": points_awarded,
            "attempted_at_dt": attempted_at_dt,
            "submitted_answer": submitted_answer,
        }.items():
            setattr(puzzle_attempts_edited_record, key, value)

        db.commit()

        db.refresh(puzzle_attempts_edited_record)

        puzzle_attempts_edited_record = (
            puzzle_attempts_edited_record.to_dict()
            if hasattr(puzzle_attempts_edited_record, "to_dict")
            else vars(puzzle_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_attempts_edited_record": puzzle_attempts_edited_record},
    }
    return res


async def delete_puzzle_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PuzzleAttempts)
    query = query.filter(and_(models.PuzzleAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        puzzle_attempts_deleted = record_to_delete.to_dict()
    else:
        puzzle_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_attempts_deleted": puzzle_attempts_deleted},
    }
    return res


async def get_user_room_history(
    request: Request,
    db: Session,
):

    query = db.query(models.UserRoomHistory)

    user_room_history_all = query.all()
    user_room_history_all = (
        [new_data.to_dict() for new_data in user_room_history_all]
        if user_room_history_all
        else user_room_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_room_history_all": user_room_history_all},
    }
    return res


async def get_user_room_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserRoomHistory)
    query = query.filter(and_(models.UserRoomHistory.id == id))

    user_room_history_one = query.first()

    user_room_history_one = (
        (
            user_room_history_one.to_dict()
            if hasattr(user_room_history_one, "to_dict")
            else vars(user_room_history_one)
        )
        if user_room_history_one
        else user_room_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_room_history_one": user_room_history_one},
    }
    return res


async def post_user_room_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserRoomHistory,
):
    user_id: Union[int, float] = raw_data.user_id
    room_id: Union[int, float] = raw_data.room_id
    session_id: Union[int, float] = raw_data.session_id
    theme: str = raw_data.theme
    difficulty: str = raw_data.difficulty
    final_score: Union[int, float] = raw_data.final_score
    star_rating: Union[int, float] = raw_data.star_rating
    completed: Union[int, float] = raw_data.completed
    is_favorited: Union[int, float] = raw_data.is_favorited
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)

    record_to_be_added = {
        "theme": theme,
        "room_id": room_id,
        "user_id": user_id,
        "completed": completed,
        "difficulty": difficulty,
        "session_id": session_id,
        "final_score": final_score,
        "star_rating": star_rating,
        "is_favorited": is_favorited,
        "played_at_dt": played_at_dt,
    }
    new_user_room_history = models.UserRoomHistory(**record_to_be_added)
    db.add(new_user_room_history)
    db.commit()
    db.refresh(new_user_room_history)
    user_room_history_inserted_record = new_user_room_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_room_history_inserted_record": user_room_history_inserted_record
        },
    }
    return res


async def put_user_room_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserRoomHistoryId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    room_id: Union[int, float] = raw_data.room_id
    session_id: Union[int, float] = raw_data.session_id
    theme: str = raw_data.theme
    difficulty: str = raw_data.difficulty
    final_score: Union[int, float] = raw_data.final_score
    star_rating: Union[int, float] = raw_data.star_rating
    completed: Union[int, float] = raw_data.completed
    is_favorited: Union[int, float] = raw_data.is_favorited
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)

    query = db.query(models.UserRoomHistory)
    query = query.filter(and_(models.UserRoomHistory.id == id))
    user_room_history_edited_record = query.first()

    if user_room_history_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "room_id": room_id,
            "user_id": user_id,
            "completed": completed,
            "difficulty": difficulty,
            "session_id": session_id,
            "final_score": final_score,
            "star_rating": star_rating,
            "is_favorited": is_favorited,
            "played_at_dt": played_at_dt,
        }.items():
            setattr(user_room_history_edited_record, key, value)

        db.commit()

        db.refresh(user_room_history_edited_record)

        user_room_history_edited_record = (
            user_room_history_edited_record.to_dict()
            if hasattr(user_room_history_edited_record, "to_dict")
            else vars(user_room_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_room_history_edited_record": user_room_history_edited_record},
    }
    return res


async def delete_user_room_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserRoomHistory)
    query = query.filter(and_(models.UserRoomHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_room_history_deleted = record_to_delete.to_dict()
    else:
        user_room_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_room_history_deleted": user_room_history_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """olrIFyEcwI0Ky9QK7PpifibiIlBMSXtpR-7MGHCtJwU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_user_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPreferences)

    user_preferences_all = query.all()
    user_preferences_all = (
        [new_data.to_dict() for new_data in user_preferences_all]
        if user_preferences_all
        else user_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_all": user_preferences_all},
    }
    return res


async def get_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    user_preferences_one = query.first()

    user_preferences_one = (
        (
            user_preferences_one.to_dict()
            if hasattr(user_preferences_one, "to_dict")
            else vars(user_preferences_one)
        )
        if user_preferences_one
        else user_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_one": user_preferences_one},
    }
    return res


async def post_user_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    preferred_theme: str = raw_data.preferred_theme
    preferred_difficulty: str = raw_data.preferred_difficulty
    high_contrast_mode: Union[int, float] = raw_data.high_contrast_mode
    colorblind_mode: Union[int, float] = raw_data.colorblind_mode
    sound_enabled: Union[int, float] = raw_data.sound_enabled
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "sound_enabled": sound_enabled,
        "updated_at_dt": updated_at_dt,
        "colorblind_mode": colorblind_mode,
        "preferred_theme": preferred_theme,
        "high_contrast_mode": high_contrast_mode,
        "preferred_difficulty": preferred_difficulty,
    }
    new_user_preferences = models.UserPreferences(**record_to_be_added)
    db.add(new_user_preferences)
    db.commit()
    db.refresh(new_user_preferences)
    user_preferences_inserted_record = new_user_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_inserted_record": user_preferences_inserted_record},
    }
    return res


async def put_user_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    preferred_theme: str = raw_data.preferred_theme
    preferred_difficulty: str = raw_data.preferred_difficulty
    high_contrast_mode: Union[int, float] = raw_data.high_contrast_mode
    colorblind_mode: Union[int, float] = raw_data.colorblind_mode
    sound_enabled: Union[int, float] = raw_data.sound_enabled
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))
    user_preferences_edited_record = query.first()

    if user_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "sound_enabled": sound_enabled,
            "updated_at_dt": updated_at_dt,
            "colorblind_mode": colorblind_mode,
            "preferred_theme": preferred_theme,
            "high_contrast_mode": high_contrast_mode,
            "preferred_difficulty": preferred_difficulty,
        }.items():
            setattr(user_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_preferences_edited_record)

        user_preferences_edited_record = (
            user_preferences_edited_record.to_dict()
            if hasattr(user_preferences_edited_record, "to_dict")
            else vars(user_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_edited_record": user_preferences_edited_record},
    }
    return res


async def delete_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_preferences_deleted = record_to_delete.to_dict()
    else:
        user_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_deleted": user_preferences_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """olrIFyEcwI0Ky9QK7PpifibiIlBMSXtpR-7MGHCtJwU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW00Mzg2ODdAeW9wbWFpbC5jb20iLCAidXNlcl9pZCI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEzIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MDMwNTEwNCwgImV4cGlyeV90aW1lIjogMTc4MDMwNTEwNH36FwlCbxYcgan5KZIcf60Wjb0T_7WPj7b7VlGVQ73QsvH2HhJpnoTvV9rIM4NjdLyNjkxVQQNCe19TkKDQFJ4A",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_dbb86c1aed134b0791999a01df95b3ed",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """olrIFyEcwI0Ky9QK7PpifibiIlBMSXtpR-7MGHCtJwU=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
