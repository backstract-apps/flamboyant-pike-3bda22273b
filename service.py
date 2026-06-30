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
    if isinstance(date_string, datetime):
        return date_string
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtYWxsZWxhYXJ1QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjUzMWRjY2M4MzYwNTRmMTJhZmU1OGE5ZGRjZDYxYzNjIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIk1hbGxlbGFBcnVuYSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzQxMzkxOSwgImV4cGlyeV90aW1lIjogMTc4MzQxMzkxOX2MSizdCzKXg3nyEHYLexMfsxKNWebtpDH0yZ8JyYTbXH4ganjGrMZ8iwkiPLTyrMnbjJFKY5harKnAsbY3tHQM",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_d943c6bc06234d21807425d940d03fa0",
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


async def get_sos_events(
    request: Request,
    db: Session,
):

    query = db.query(models.SosEvents)

    sos_events_all = query.all()
    sos_events_all = (
        [new_data.to_dict() for new_data in sos_events_all]
        if sos_events_all
        else sos_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_all": sos_events_all},
    }
    return res


async def get_emergency_contacts(
    request: Request,
    db: Session,
):

    query = db.query(models.EmergencyContacts)

    emergency_contacts_all = query.all()
    emergency_contacts_all = (
        [new_data.to_dict() for new_data in emergency_contacts_all]
        if emergency_contacts_all
        else emergency_contacts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_contacts_all": emergency_contacts_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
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


async def get_sos_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))

    sos_events_one = query.first()

    sos_events_one = (
        (
            sos_events_one.to_dict()
            if hasattr(sos_events_one, "to_dict")
            else vars(sos_events_one)
        )
        if sos_events_one
        else sos_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_one": sos_events_one},
    }
    return res


async def post_sos_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostSosEvents,
):
    user_id: Union[int, float] = raw_data.user_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    maps_link: str = raw_data.maps_link
    message_variant: str = raw_data.message_variant
    message_text: str = raw_data.message_text
    contacts_notified_count: Union[int, float] = raw_data.contacts_notified_count
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "latitude": latitude,
        "longitude": longitude,
        "maps_link": maps_link,
        "message_text": message_text,
        "message_variant": message_variant,
        "triggered_at_dt": triggered_at_dt,
        "contacts_notified_count": contacts_notified_count,
    }
    new_sos_events = models.SosEvents(**record_to_be_added)
    db.add(new_sos_events)
    db.commit()
    db.refresh(new_sos_events)
    sos_events_inserted_record = new_sos_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_inserted_record": sos_events_inserted_record},
    }
    return res


async def put_sos_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSosEventsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    maps_link: str = raw_data.maps_link
    message_variant: str = raw_data.message_variant
    message_text: str = raw_data.message_text
    contacts_notified_count: Union[int, float] = raw_data.contacts_notified_count
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))
    sos_events_edited_record = query.first()

    if sos_events_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "latitude": latitude,
            "longitude": longitude,
            "maps_link": maps_link,
            "message_text": message_text,
            "message_variant": message_variant,
            "triggered_at_dt": triggered_at_dt,
            "contacts_notified_count": contacts_notified_count,
        }.items():
            setattr(sos_events_edited_record, key, value)

        db.commit()

        db.refresh(sos_events_edited_record)

        sos_events_edited_record = (
            sos_events_edited_record.to_dict()
            if hasattr(sos_events_edited_record, "to_dict")
            else vars(sos_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_edited_record": sos_events_edited_record},
    }
    return res


async def delete_sos_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sos_events_deleted = record_to_delete.to_dict()
    else:
        sos_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_deleted": sos_events_deleted},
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

    secret_key = """ZCOG-n7HWkJ8FPvCiTJrqC1rCThM3fT9vD7lEqKQaZQ="""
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


async def get_emergency_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmergencyContacts)
    query = query.filter(and_(models.EmergencyContacts.id == id))

    emergency_contacts_one = query.first()

    emergency_contacts_one = (
        (
            emergency_contacts_one.to_dict()
            if hasattr(emergency_contacts_one, "to_dict")
            else vars(emergency_contacts_one)
        )
        if emergency_contacts_one
        else emergency_contacts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_contacts_one": emergency_contacts_one},
    }
    return res


async def post_emergency_contacts(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmergencyContacts,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "phone": phone,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_emergency_contacts = models.EmergencyContacts(**record_to_be_added)
    db.add(new_emergency_contacts)
    db.commit()
    db.refresh(new_emergency_contacts)
    emergency_contacts_inserted_record = new_emergency_contacts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "emergency_contacts_inserted_record": emergency_contacts_inserted_record
        },
    }
    return res


async def put_emergency_contacts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmergencyContactsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EmergencyContacts)
    query = query.filter(and_(models.EmergencyContacts.id == id))
    emergency_contacts_edited_record = query.first()

    if emergency_contacts_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "phone": phone,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(emergency_contacts_edited_record, key, value)

        db.commit()

        db.refresh(emergency_contacts_edited_record)

        emergency_contacts_edited_record = (
            emergency_contacts_edited_record.to_dict()
            if hasattr(emergency_contacts_edited_record, "to_dict")
            else vars(emergency_contacts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_contacts_edited_record": emergency_contacts_edited_record},
    }
    return res


async def delete_emergency_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmergencyContacts)
    query = query.filter(and_(models.EmergencyContacts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        emergency_contacts_deleted = record_to_delete.to_dict()
    else:
        emergency_contacts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_contacts_deleted": emergency_contacts_deleted},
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

    secret_key = """ZCOG-n7HWkJ8FPvCiTJrqC1rCThM3fT9vD7lEqKQaZQ="""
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


async def get_cached_locations(
    request: Request,
    db: Session,
):

    query = db.query(models.CachedLocations)

    cached_locations_all = query.all()
    cached_locations_all = (
        [new_data.to_dict() for new_data in cached_locations_all]
        if cached_locations_all
        else cached_locations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cached_locations_all": cached_locations_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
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


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "created_at_dt": created_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def get_cached_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CachedLocations)
    query = query.filter(and_(models.CachedLocations.id == id))

    cached_locations_one = query.first()

    cached_locations_one = (
        (
            cached_locations_one.to_dict()
            if hasattr(cached_locations_one, "to_dict")
            else vars(cached_locations_one)
        )
        if cached_locations_one
        else cached_locations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cached_locations_one": cached_locations_one},
    }
    return res


async def post_cached_locations(
    request: Request,
    db: Session,
    raw_data: schemas.PostCachedLocations,
):
    user_id: Union[int, float] = raw_data.user_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    accuracy: float = raw_data.accuracy
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "accuracy": accuracy,
        "latitude": latitude,
        "longitude": longitude,
        "updated_at_dt": updated_at_dt,
    }
    new_cached_locations = models.CachedLocations(**record_to_be_added)
    db.add(new_cached_locations)
    db.commit()
    db.refresh(new_cached_locations)
    cached_locations_inserted_record = new_cached_locations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cached_locations_inserted_record": cached_locations_inserted_record},
    }
    return res


async def put_cached_locations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCachedLocationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    accuracy: float = raw_data.accuracy
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CachedLocations)
    query = query.filter(and_(models.CachedLocations.id == id))
    cached_locations_edited_record = query.first()

    if cached_locations_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "accuracy": accuracy,
            "latitude": latitude,
            "longitude": longitude,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(cached_locations_edited_record, key, value)

        db.commit()

        db.refresh(cached_locations_edited_record)

        cached_locations_edited_record = (
            cached_locations_edited_record.to_dict()
            if hasattr(cached_locations_edited_record, "to_dict")
            else vars(cached_locations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cached_locations_edited_record": cached_locations_edited_record},
    }
    return res


async def delete_cached_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CachedLocations)
    query = query.filter(and_(models.CachedLocations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cached_locations_deleted = record_to_delete.to_dict()
    else:
        cached_locations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cached_locations_deleted": cached_locations_deleted},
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


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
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
            """ZCOG-n7HWkJ8FPvCiTJrqC1rCThM3fT9vD7lEqKQaZQ=""",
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
