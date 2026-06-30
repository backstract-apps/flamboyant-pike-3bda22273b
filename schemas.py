from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CachedLocations(BaseModel):
    user_id: int
    latitude: float
    longitude: float
    accuracy: Optional[float]=None
    updated_at_dt: Optional[Any]=None


class ReadCachedLocations(BaseModel):
    user_id: int
    latitude: float
    longitude: float
    accuracy: Optional[float]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EmergencyContacts(BaseModel):
    user_id: int
    name: str
    phone: str
    created_at_dt: Optional[Any]=None


class ReadEmergencyContacts(BaseModel):
    user_id: int
    name: str
    phone: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SosEvents(BaseModel):
    user_id: int
    latitude: float
    longitude: float
    maps_link: Optional[str]=None
    message_variant: str
    message_text: str
    contacts_notified_count: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[Any]=None


class ReadSosEvents(BaseModel):
    user_id: int
    latitude: float
    longitude: float
    maps_link: Optional[str]=None
    message_variant: str
    message_text: str
    contacts_notified_count: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: str
    phone: str
    created_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: str
    phone: str
    created_at_dt: Optional[Any]=None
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




class PostSosEvents(BaseModel):
    user_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    maps_link: Optional[str]=None
    message_variant: str = Field(..., max_length=50)
    message_text: str = Field(..., max_length=100)
    contacts_notified_count: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSosEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    maps_link: Optional[str]=None
    message_variant: str = Field(..., max_length=50)
    message_text: str = Field(..., max_length=100)
    contacts_notified_count: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEmergencyContacts(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEmergencyContactsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    full_name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCachedLocations(BaseModel):
    user_id: int = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    accuracy: Optional[Any]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCachedLocationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    accuracy: Optional[Any]=None
    updated_at_dt: Optional[str]=None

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



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    full_name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSosEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_sos_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSosEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sos_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEmergencyContactsIdQueryParams(BaseModel):
    """Query parameter validation for get_emergency_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmergencyContactsIdQueryParams(BaseModel):
    """Query parameter validation for delete_emergency_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCachedLocationsIdQueryParams(BaseModel):
    """Query parameter validation for get_cached_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCachedLocationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cached_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
