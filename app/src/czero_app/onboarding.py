# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Human sign-in and explicit approval around the bounded Core handoff."""
from functools import partial
import re

from anyio import to_thread
from fastapi import Depends, HTTPException, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, ConfigDict, Field

from czero_app.oauth_flow import flow_url, selected, login_url
from czero_core.oauth_consent import ConsentRejected
from czero_core.cimd import CimdRejected
from czero_core.client_onboarding import OnboardingRejected
from czero_core.identity import PermissionDenied, Role
from czero_core.oauth_clients import ClientConflict
from czero_core.renewal import RenewalRejected
from czero_core.sessions import SessionRejected


def pending(request):
    try:
        tokens = selected(request)
    except ConsentRejected:
        raise OnboardingRejected() from None
    if tokens is not None:
        if not hasattr(request.app.state.oauth_consent, 'review'):
            raise OnboardingRejected()
        return tokens
    if hasattr(request.app.state.oauth_consent, 'review'):
        raise OnboardingRejected()
    match = re.fullmatch(r'([A-Za-z0-9_-]{43})\.([A-Za-z0-9_-]{43})',
                         request.cookies.get('c0_onboarding', ''))
    if match is None:
        raise OnboardingRejected()
    return match.groups()


class ConnectionScopes(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    scopes: list[str] = Field(min_length=1, max_length=3)


class ConnectionApproval(ConnectionScopes):
    metadata_digest: str = Field(pattern=r'^[0-9a-f]{64}$')
    review_id: str = Field(pattern=r'^[0-9a-f]{64}$')
    expected_revision: int | None = Field(default=None, ge=1, le=2147483646)


def install_onboarding_routes(app, service, cimd, auth, read_context, write_context,
                              browser_session):
    def next_response(request, consent):
        flow = request.query_params.get('flow')
        response = JSONResponse({'next': flow_url('/oauth/consent', flow)},
            headers={'Cache-Control':'no-store', 'Referrer-Policy':'no-referrer'})
        if not flow:
            response.set_cookie('c0_consent', consent.request + '.' + consent.binding,
                max_age=300, secure=True, httponly=True, samesite='lax', path='/')
            response.delete_cookie('c0_onboarding', path='/', secure=True, httponly=True, samesite='lax')
        return response

    @app.get('/oauth/connect', include_in_schema=False)
    def page(request: Request):
        try:
            service.available(*pending(request))
        except OnboardingRejected:
            if 'text/html' in request.headers.get('accept', ''):
                flow = request.query_params.get('flow')
                if flow and app.state.verified_oauth_flow(request, 'consent', flow):
                    return RedirectResponse(flow_url('/oauth/consent', flow), status_code=302,
                        headers={'Cache-Control':'no-store','Referrer-Policy':'no-referrer'})
                response = app.state.website.render({'error':'flow_unavailable'}, status_code=410)
                response.headers['Referrer-Policy'] = 'no-referrer'
                return response
        else:
            try:
                browser_session(request)
            except (SessionRejected, RenewalRejected):
                response = RedirectResponse(login_url('connect', request.query_params.get('flow')), status_code=302,
                    headers={'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer'})
                if request.cookies.get('c0_session'):
                    response.delete_cookie('c0_session', path='/', secure=True, httponly=True, samesite='lax')
                return response
        response = app.state.website.render()
        response.headers['Referrer-Policy'] = 'no-referrer'
        return response

    @app.post('/oauth/connect/request', include_in_schema=False)
    async def submit(request: Request, context=Depends(write_context)):
        session = await to_thread.run_sync(partial(browser_session, request))
        tokens = pending(request)
        try:
            view = await to_thread.run_sync(partial(service.submit, session, *tokens, review_requested=False))
        except OnboardingRejected:
            # The previous response may have been lost after the handoff committed.
            if 'flow' in request.query_params:
                try:
                    await to_thread.run_sync(partial(app.state.oauth_consent.review, session, *tokens))
                except ConsentRejected:
                    raise OnboardingRejected() from None
                return next_response(request, None)
            raise
        if view['self_service_allowed'] and 'c0:read' in view['scopes']:
            # Fetch only after first-party sign-in and CSRF-bound account admission.
            fetched = await cimd.fetcher.fetch(view['metadata_url'], cache=True)
            session = await to_thread.run_sync(partial(browser_session, request))
            try:
                await to_thread.run_sync(partial(service.register_reader, session, *tokens,
                    fetched.metadata, cache_seconds=fetched.remaining))
            except ValueError as error:
                if error.args != ('oauth_client_limit',):
                    raise
                raise HTTPException(409, 'oauth_client_limit', headers={
                    'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer',
                }) from None
            view = await to_thread.run_sync(partial(service.view, session, *tokens))
        eligible = set(view['eligible_scopes'])
        scopes = eligible & set(view['allowed_scopes'])
        if view['approved'] and scopes and eligible == scopes:
            verification = await cimd.verification(view['metadata_url'])
            session = await to_thread.run_sync(partial(browser_session, request))
            consent = await to_thread.run_sync(partial(service.complete, session, *tokens,
                scopes=scopes, verification=verification, **({'preserve_flow':True} if 'flow' in request.query_params else {})))
            return next_response(request, consent)
        if not scopes and not view['review_requested']:
            view = await to_thread.run_sync(partial(service.submit, session, *tokens))
        profile = await to_thread.run_sync(partial(auth.access.profile, session.actor))
        return JSONResponse(jsonable_encoder({
            **view, 'profile': profile, 'csrf_token': session.csrf_token}),
            headers={'Cache-Control': 'no-store'})

    @app.post('/oauth/connect/review', include_in_schema=False)
    async def request_review(request: Request, context=Depends(write_context)):
        session = await to_thread.run_sync(partial(browser_session, request))
        await to_thread.run_sync(partial(service.submit, session, *pending(request)))
        return Response(status_code=204, headers={'Cache-Control': 'no-store'})

    @app.post('/oauth/connect/preview', include_in_schema=False)
    async def preview(request: Request, context=Depends(write_context)):
        tokens = pending(request)

        def current_review():
            session = browser_session(request)
            auth.access.authorize(session.actor, Role.ADMIN)
            return session, service.view(session, *tokens)

        session, view = await to_thread.run_sync(current_review)
        fetched = await cimd.preview(session.actor, view['metadata_url'])
        _, current = await to_thread.run_sync(current_review)
        metadata = fetched.metadata
        if (current['metadata_url'] != metadata.client_id
                or not service.grants.clients.redirect_uri_matches(current['callback'], metadata.redirect_uris)):
            raise ClientConflict()
        return JSONResponse({
            'descriptor': metadata.descriptor(), 'metadata_digest': metadata.digest,
            'callback': current['callback'], 'review_id': current['review_id'],
        }, headers={'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer'})

    @app.post('/oauth/connect/approve', include_in_schema=False)
    async def approve(request: Request, data: ConnectionApproval, context=Depends(write_context)):
        tokens = pending(request)
        session = await to_thread.run_sync(partial(browser_session, request))
        view = await to_thread.run_sync(partial(service.view, session, *tokens))
        if view['review_id'] != data.review_id or len(set(data.scopes)) != len(data.scopes):
            raise OnboardingRejected()
        await to_thread.run_sync(partial(auth.access.authorize, session.actor, Role.ADMIN))
        fetched = await cimd.preview(session.actor, view['metadata_url'])
        session = await to_thread.run_sync(partial(browser_session, request))
        await to_thread.run_sync(partial(service.submit, session, *tokens))
        try:
            await to_thread.run_sync(partial(service.approve, session, *tokens, fetched.metadata,
                scopes=set(data.scopes), expected_digest=data.metadata_digest,
                expected_revision=data.expected_revision, review_id=data.review_id,
                cache_seconds=fetched.remaining))
        except (OnboardingRejected, ClientConflict, CimdRejected, PermissionDenied):
            raise
        except ValueError:
            raise HTTPException(422, 'invalid_client_metadata') from None
        cimd.fetcher.remember(view['metadata_url'], fetched)
        return Response(status_code=204, headers={'Cache-Control': 'no-store'})

    @app.post('/oauth/connect/continue', include_in_schema=False)
    async def proceed(request: Request, data: ConnectionScopes, context=Depends(write_context)):
        if len(set(data.scopes)) != len(data.scopes):
            raise OnboardingRejected()
        session = await to_thread.run_sync(partial(browser_session, request))
        tokens = pending(request)
        view = await to_thread.run_sync(partial(service.view, session, *tokens))
        verification = await cimd.verification(view['metadata_url'])
        session = await to_thread.run_sync(partial(browser_session, request))
        consent = await to_thread.run_sync(partial(service.complete, session, *tokens,
            scopes=set(data.scopes), verification=verification, **({'preserve_flow':True} if 'flow' in request.query_params else {})))
        return next_response(request, consent)

    @app.get('/api/v1/oauth/connection-requests')
    def requests(context=Depends(read_context)):
        return {'requests': service.requests(context.actor)}

    @app.exception_handler(OnboardingRejected)
    def rejected(request, error):
        request.state.c0_auth_reason = 'onboarding_unavailable'
        return JSONResponse({'detail': 'connection_request_unavailable'}, status_code=410,
                            headers={'Cache-Control': 'no-store'})
