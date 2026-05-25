from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class EscapeRooms(Base):
    __tablename__ = "escape_rooms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    theme = Column(String)
    difficulty = Column(String)
    time_limit_minutes = Column(Integer)
    narrative = Column(String, nullable=True)
    puzzle_count = Column(Integer)
    hidden_object_count = Column(Integer)
    is_template = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FoundObjects(Base):
    __tablename__ = "found_objects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    hidden_object_id = Column(Integer)
    found_by_user_id = Column(Integer, nullable=True)
    found_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HiddenObjects(Base):
    __tablename__ = "hidden_objects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer)
    object_name = Column(String)
    object_description = Column(String, nullable=True)
    location_hint = Column(String, nullable=True)
    points_value = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HintRequests(Base):
    __tablename__ = "hint_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    puzzle_id = Column(Integer)
    user_id = Column(Integer, nullable=True)
    hint_tier = Column(Integer)
    points_deducted = Column(Integer)
    requested_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaderboardEntries(Base):
    __tablename__ = "leaderboard_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    user_id = Column(Integer)
    room_id = Column(Integer)
    final_score = Column(Integer)
    time_taken_seconds = Column(Integer, nullable=True)
    star_rating = Column(Integer, nullable=True)
    puzzles_solved = Column(Integer)
    hints_used = Column(Integer)
    recorded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PuzzleAttempts(Base):
    __tablename__ = "puzzle_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    puzzle_id = Column(Integer)
    user_id = Column(Integer, nullable=True)
    submitted_answer = Column(String)
    is_correct = Column(Integer)
    points_awarded = Column(Integer)
    attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Puzzles(Base):
    __tablename__ = "puzzles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer)
    puzzle_type = Column(String)
    question_text = Column(String)
    answer = Column(String)
    hint_1 = Column(String, nullable=True)
    hint_2 = Column(String, nullable=True)
    hint_3 = Column(String, nullable=True)
    order_index = Column(Integer)
    points_value = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionPlayers(Base):
    __tablename__ = "session_players"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    user_id = Column(Integer, nullable=True)
    guest_display_name = Column(String, nullable=True)
    role = Column(String)
    final_score = Column(Integer)
    hints_used = Column(Integer)
    puzzles_solved = Column(Integer)
    star_rating = Column(Integer, nullable=True)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sessions(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer)
    host_user_id = Column(Integer)
    room_code = Column(String)
    status = Column(String)
    time_remaining_seconds = Column(Integer, nullable=True)
    hints_used_total = Column(Integer)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserBadges(Base):
    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    badge_code = Column(String)
    badge_name = Column(String)
    badge_description = Column(String, nullable=True)
    awarded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    preferred_theme = Column(String, nullable=True)
    preferred_difficulty = Column(String, nullable=True)
    high_contrast_mode = Column(Integer)
    colorblind_mode = Column(Integer)
    sound_enabled = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserRoomHistory(Base):
    __tablename__ = "user_room_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    room_id = Column(Integer)
    session_id = Column(Integer)
    theme = Column(String)
    difficulty = Column(String)
    final_score = Column(Integer)
    star_rating = Column(Integer, nullable=True)
    completed = Column(Integer)
    is_favorited = Column(Integer)
    played_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


