from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class EscapeRooms(BaseModel):
    theme: str
    difficulty: str
    time_limit_minutes: int
    narrative: Optional[str]=None
    puzzle_count: int
    hidden_object_count: int
    is_template: int
    created_at_dt: Optional[Any]=None


class ReadEscapeRooms(BaseModel):
    theme: str
    difficulty: str
    time_limit_minutes: int
    narrative: Optional[str]=None
    puzzle_count: int
    hidden_object_count: int
    is_template: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FoundObjects(BaseModel):
    session_id: int
    hidden_object_id: int
    found_by_user_id: Optional[Union[int, float]]=None
    found_at_dt: Optional[Any]=None


class ReadFoundObjects(BaseModel):
    session_id: int
    hidden_object_id: int
    found_by_user_id: Optional[Union[int, float]]=None
    found_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HiddenObjects(BaseModel):
    room_id: int
    object_name: str
    object_description: Optional[str]=None
    location_hint: Optional[str]=None
    points_value: int
    created_at_dt: Optional[Any]=None


class ReadHiddenObjects(BaseModel):
    room_id: int
    object_name: str
    object_description: Optional[str]=None
    location_hint: Optional[str]=None
    points_value: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HintRequests(BaseModel):
    session_id: int
    puzzle_id: int
    user_id: Optional[Union[int, float]]=None
    hint_tier: int
    points_deducted: int
    requested_at_dt: Optional[Any]=None


class ReadHintRequests(BaseModel):
    session_id: int
    puzzle_id: int
    user_id: Optional[Union[int, float]]=None
    hint_tier: int
    points_deducted: int
    requested_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaderboardEntries(BaseModel):
    session_id: int
    user_id: int
    room_id: int
    final_score: int
    time_taken_seconds: Optional[Union[int, float]]=None
    star_rating: Optional[Union[int, float]]=None
    puzzles_solved: int
    hints_used: int
    recorded_at_dt: Optional[Any]=None


class ReadLeaderboardEntries(BaseModel):
    session_id: int
    user_id: int
    room_id: int
    final_score: int
    time_taken_seconds: Optional[Union[int, float]]=None
    star_rating: Optional[Union[int, float]]=None
    puzzles_solved: int
    hints_used: int
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PuzzleAttempts(BaseModel):
    session_id: int
    puzzle_id: int
    user_id: Optional[Union[int, float]]=None
    submitted_answer: str
    is_correct: int
    points_awarded: int
    attempted_at_dt: Optional[Any]=None


class ReadPuzzleAttempts(BaseModel):
    session_id: int
    puzzle_id: int
    user_id: Optional[Union[int, float]]=None
    submitted_answer: str
    is_correct: int
    points_awarded: int
    attempted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Puzzles(BaseModel):
    room_id: int
    puzzle_type: str
    question_text: str
    answer: str
    hint_1: Optional[str]=None
    hint_2: Optional[str]=None
    hint_3: Optional[str]=None
    order_index: int
    points_value: int
    created_at_dt: Optional[Any]=None


class ReadPuzzles(BaseModel):
    room_id: int
    puzzle_type: str
    question_text: str
    answer: str
    hint_1: Optional[str]=None
    hint_2: Optional[str]=None
    hint_3: Optional[str]=None
    order_index: int
    points_value: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionPlayers(BaseModel):
    session_id: int
    user_id: Optional[Union[int, float]]=None
    guest_display_name: Optional[str]=None
    role: str
    final_score: int
    hints_used: int
    puzzles_solved: int
    star_rating: Optional[Union[int, float]]=None
    joined_at_dt: Optional[Any]=None


class ReadSessionPlayers(BaseModel):
    session_id: int
    user_id: Optional[Union[int, float]]=None
    guest_display_name: Optional[str]=None
    role: str
    final_score: int
    hints_used: int
    puzzles_solved: int
    star_rating: Optional[Union[int, float]]=None
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sessions(BaseModel):
    room_id: int
    host_user_id: int
    room_code: str
    status: str
    time_remaining_seconds: Optional[Union[int, float]]=None
    hints_used_total: int
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSessions(BaseModel):
    room_id: int
    host_user_id: int
    room_code: str
    status: str
    time_remaining_seconds: Optional[Union[int, float]]=None
    hints_used_total: int
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserBadges(BaseModel):
    user_id: int
    badge_code: str
    badge_name: str
    badge_description: Optional[str]=None
    awarded_at_dt: Optional[Any]=None


class ReadUserBadges(BaseModel):
    user_id: int
    badge_code: str
    badge_name: str
    badge_description: Optional[str]=None
    awarded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    user_id: int
    preferred_theme: Optional[str]=None
    preferred_difficulty: Optional[str]=None
    high_contrast_mode: int
    colorblind_mode: int
    sound_enabled: int
    updated_at_dt: Optional[Any]=None


class ReadUserPreferences(BaseModel):
    user_id: int
    preferred_theme: Optional[str]=None
    preferred_difficulty: Optional[str]=None
    high_contrast_mode: int
    colorblind_mode: int
    sound_enabled: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserRoomHistory(BaseModel):
    user_id: int
    room_id: int
    session_id: int
    theme: str
    difficulty: str
    final_score: int
    star_rating: Optional[Union[int, float]]=None
    completed: int
    is_favorited: int
    played_at_dt: Optional[Any]=None


class ReadUserRoomHistory(BaseModel):
    user_id: int
    room_id: int
    session_id: int
    theme: str
    difficulty: str
    final_score: int
    star_rating: Optional[Union[int, float]]=None
    completed: int
    is_favorited: int
    played_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostEscapeRooms(BaseModel):
    theme: str = Field(..., max_length=50)
    difficulty: str = Field(..., max_length=20)
    time_limit_minutes: Union[int, float] = Field(...)
    narrative: Optional[str]=None
    puzzle_count: Union[int, float] = Field(...)
    hidden_object_count: Union[int, float] = Field(...)
    is_template: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEscapeRoomsId(BaseModel):
    id: str = Field(..., max_length=100)
    theme: str = Field(..., max_length=50)
    difficulty: str = Field(..., max_length=20)
    time_limit_minutes: Union[int, float] = Field(...)
    narrative: Optional[str]=None
    puzzle_count: Union[int, float] = Field(...)
    hidden_object_count: Union[int, float] = Field(...)
    is_template: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHintRequests(BaseModel):
    session_id: Union[int, float] = Field(...)
    puzzle_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    hint_tier: Union[int, float] = Field(...)
    points_deducted: Union[int, float] = Field(...)
    requested_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHintRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    puzzle_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    hint_tier: Union[int, float] = Field(...)
    points_deducted: Union[int, float] = Field(...)
    requested_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessions(BaseModel):
    room_id: Union[int, float] = Field(...)
    host_user_id: Union[int, float] = Field(...)
    room_code: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    time_remaining_seconds: Optional[Union[int, float]]=None
    hints_used_total: Union[int, float] = Field(...)
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    room_id: Union[int, float] = Field(...)
    host_user_id: Union[int, float] = Field(...)
    room_code: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    time_remaining_seconds: Optional[Union[int, float]]=None
    hints_used_total: Union[int, float] = Field(...)
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPuzzles(BaseModel):
    room_id: Union[int, float] = Field(...)
    puzzle_type: str = Field(..., max_length=30)
    question_text: str = Field(..., max_length=100)
    answer: str = Field(..., max_length=255)
    hint_1: Optional[str]=None
    hint_2: Optional[str]=None
    hint_3: Optional[str]=None
    order_index: Union[int, float] = Field(...)
    points_value: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPuzzlesId(BaseModel):
    id: str = Field(..., max_length=100)
    room_id: Union[int, float] = Field(...)
    puzzle_type: str = Field(..., max_length=30)
    question_text: str = Field(..., max_length=100)
    answer: str = Field(..., max_length=255)
    hint_1: Optional[str]=None
    hint_2: Optional[str]=None
    hint_3: Optional[str]=None
    order_index: Union[int, float] = Field(...)
    points_value: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFoundObjects(BaseModel):
    session_id: Union[int, float] = Field(...)
    hidden_object_id: Union[int, float] = Field(...)
    found_by_user_id: Optional[Union[int, float]]=None
    found_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFoundObjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    hidden_object_id: Union[int, float] = Field(...)
    found_by_user_id: Optional[Union[int, float]]=None
    found_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionPlayers(BaseModel):
    session_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    guest_display_name: Optional[str]=None
    role: str = Field(..., max_length=20)
    final_score: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    puzzles_solved: Union[int, float] = Field(...)
    star_rating: Optional[Union[int, float]]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionPlayersId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    guest_display_name: Optional[str]=None
    role: str = Field(..., max_length=20)
    final_score: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    puzzles_solved: Union[int, float] = Field(...)
    star_rating: Optional[Union[int, float]]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardEntries(BaseModel):
    session_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    room_id: Union[int, float] = Field(...)
    final_score: Union[int, float] = Field(...)
    time_taken_seconds: Optional[Union[int, float]]=None
    star_rating: Optional[Union[int, float]]=None
    puzzles_solved: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    room_id: Union[int, float] = Field(...)
    final_score: Union[int, float] = Field(...)
    time_taken_seconds: Optional[Union[int, float]]=None
    star_rating: Optional[Union[int, float]]=None
    puzzles_solved: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserBadges(BaseModel):
    user_id: Union[int, float] = Field(...)
    badge_code: str = Field(..., max_length=50)
    badge_name: str = Field(..., max_length=100)
    badge_description: Optional[str]=None
    awarded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    badge_code: str = Field(..., max_length=50)
    badge_name: str = Field(..., max_length=100)
    badge_description: Optional[str]=None
    awarded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHiddenObjects(BaseModel):
    room_id: Union[int, float] = Field(...)
    object_name: str = Field(..., max_length=100)
    object_description: Optional[str]=None
    location_hint: Optional[str]=None
    points_value: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHiddenObjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    room_id: Union[int, float] = Field(...)
    object_name: str = Field(..., max_length=100)
    object_description: Optional[str]=None
    location_hint: Optional[str]=None
    points_value: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPuzzleAttempts(BaseModel):
    session_id: Union[int, float] = Field(...)
    puzzle_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    submitted_answer: str = Field(..., max_length=255)
    is_correct: Union[int, float] = Field(...)
    points_awarded: Union[int, float] = Field(...)
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPuzzleAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    puzzle_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    submitted_answer: str = Field(..., max_length=255)
    is_correct: Union[int, float] = Field(...)
    points_awarded: Union[int, float] = Field(...)
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserRoomHistory(BaseModel):
    user_id: Union[int, float] = Field(...)
    room_id: Union[int, float] = Field(...)
    session_id: Union[int, float] = Field(...)
    theme: str = Field(..., max_length=50)
    difficulty: str = Field(..., max_length=20)
    final_score: Union[int, float] = Field(...)
    star_rating: Optional[Union[int, float]]=None
    completed: Union[int, float] = Field(...)
    is_favorited: Union[int, float] = Field(...)
    played_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserRoomHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    room_id: Union[int, float] = Field(...)
    session_id: Union[int, float] = Field(...)
    theme: str = Field(..., max_length=50)
    difficulty: str = Field(..., max_length=20)
    final_score: Union[int, float] = Field(...)
    star_rating: Optional[Union[int, float]]=None
    completed: Union[int, float] = Field(...)
    is_favorited: Union[int, float] = Field(...)
    played_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    preferred_theme: Optional[str]=None
    preferred_difficulty: Optional[str]=None
    high_contrast_mode: Union[int, float] = Field(...)
    colorblind_mode: Union[int, float] = Field(...)
    sound_enabled: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    preferred_theme: Optional[str]=None
    preferred_difficulty: Optional[str]=None
    high_contrast_mode: Union[int, float] = Field(...)
    colorblind_mode: Union[int, float] = Field(...)
    sound_enabled: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetEscapeRoomsIdQueryParams(BaseModel):
    """Query parameter validation for get_escape_rooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEscapeRoomsIdQueryParams(BaseModel):
    """Query parameter validation for delete_escape_rooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHintRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_hint_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHintRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hint_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPuzzlesIdQueryParams(BaseModel):
    """Query parameter validation for get_puzzles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePuzzlesIdQueryParams(BaseModel):
    """Query parameter validation for delete_puzzles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFoundObjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_found_objects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFoundObjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_found_objects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionPlayersIdQueryParams(BaseModel):
    """Query parameter validation for get_session_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionPlayersIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHiddenObjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_hidden_objects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHiddenObjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hidden_objects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPuzzleAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_puzzle_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePuzzleAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_puzzle_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserRoomHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_user_room_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserRoomHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_room_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
