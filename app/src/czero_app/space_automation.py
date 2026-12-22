# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Typed REST and MCP operations over the same space automation service."""
from typing import Literal
from uuid import UUID

from fastapi import Depends
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from czero_core.identity import Role
from czero_app.auth import RequestAccess


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)


class Feature(Strict):
    enabled: bool
    prompt: str = Field(min_length=1,max_length=4096)
    time: str = Field(pattern=r'^([01][0-9]|2[0-3]):[0-5][0-9]$')
    weekday: Literal['monday','tuesday','wednesday','thursday','friday','saturday','sunday']


class Schedule(Feature):
    frequency: Literal['daily','weekly']


class Wiki(Feature):
    weekly_time: str = Field(pattern=r'^([01][0-9]|2[0-3]):[0-5][0-9]$')
    publication_mode: Literal['queue_only','automatic_supported']


class Settings(Strict):
    purpose: str = Field(max_length=4096)
    scope: str = Field(max_length=56000)
    language: str = Field(min_length=1,max_length=35)
    timezone: str = Field(min_length=1,max_length=100)
    research: Schedule
    report: Schedule
    wiki: Wiki


class Configuration(BaseModel):
    space_id: UUID
    revision: int
    policy_revision: int
    project_revision: int
    legacy: bool
    legacy_schedule: bool
    settings: Settings


class Update(Strict):
    expected_revision: int = Field(ge=0)
    policy_revision: int = Field(ge=0)
    project_revision: int = Field(ge=0)
    convert_legacy: bool = False
    authorization_ref: str = Field(min_length=1,max_length=128)
    idempotency_key: str = Field(min_length=1,max_length=128)
    settings: Settings


class Saved(BaseModel):
    space_id: UUID
    revision: int
    policy_revision: int


class Status(Saved):
    due: list[dict]
    cycles: list[dict]
    wiki_runs: list[dict]


class Cycle(Strict):
    feature: Literal['research','report']
    local_day: str
    revision: int = Field(ge=1)
    policy_revision: int = Field(ge=0)
    action: Literal['claim','complete','partial','blocked']
    generation: int = Field(ge=0)
    lease_owner: str = Field(min_length=1,max_length=128)
    chunk_ids: list[str] = Field(default_factory=list,max_length=100)
    idempotency_key: str = Field(min_length=1,max_length=128)


class Checkpoint(BaseModel):
    space_id: UUID
    feature: Literal['research','report']
    local_day: str
    generation: int
    state: Literal['running','complete','partial','blocked']


def install(app, database, auth, read_context, write_context, invoke):
    try:
        from czero_core.space_automation import SpaceAutomation
    except ModuleNotFoundError as error:
        if error.name != 'czero_core.space_automation':
            raise
        return  # Released Core before schema 0051.
    app.state.website.space_automation = True
    service = SpaceAutomation(database, auth.access if auth else None)
    operation = app.state.operation_catalog.bind
    previous_validation = app.exception_handlers[RequestValidationError]

    @app.exception_handler(RequestValidationError)
    async def validation(request, error):
        if '/api/v1/space/automation' in request.url.path:
            return JSONResponse({'detail':'invalid_space_request'}, status_code=422)
        return await previous_validation(request, error)

    @app.get('/api/v1/space/automation',response_model=Configuration)
    @operation('space_automation_get','Read current space instructions and schedules.',Role.READER,Configuration,space_field='space_id')
    def get(space_id: UUID, context: RequestAccess=Depends(read_context)):
        return invoke(service.in_space(space_id).get,context.actor)

    @app.put('/api/v1/space/automation',response_model=Saved)
    @operation('space_automation_update','Update explicitly authorized space automations.',Role.ADMIN,Saved,
               read_only=False,space_field='space_id')
    def update(space_id: UUID,data: Update,context: RequestAccess=Depends(write_context)):
        return invoke(service.in_space(space_id).update,context.actor,**data.model_dump())

    @app.get('/api/v1/space/automation/status',response_model=Status)
    @operation('space_automation_status_get','Read pending and recent space cycles.',Role.READER,Status,space_field='space_id')
    def status(space_id: UUID,context: RequestAccess=Depends(read_context)):
        return invoke(service.in_space(space_id).status,context.actor)

    @app.post('/api/v1/space/automation/run',response_model=Checkpoint)
    @operation('space_automation_run','Coordinate an external research or report cycle.',Role.EDITOR,Checkpoint,
               read_only=False,space_field='space_id',additional_scopes=('c0:read',))
    def run(space_id: UUID,data: Cycle,context: RequestAccess=Depends(write_context)):
        return invoke(service.in_space(space_id).run,context.actor,data.model_dump(exclude={'idempotency_key'}),
                      idempotency_key=data.idempotency_key)
