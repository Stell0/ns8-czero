# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import base64
import json

import pytest

from czero_core.embeddings import profile_identity
from czero_core.retrieval_config import load_settings, default_config
from czero_app.job_handlers import build_registry


def test_api_worker_registry_load_same_native_configuration(monkeypatch, tmp_path):
    value = default_config()
    value['embedding'].update(enabled=True, endpoint='https://provider.example.test/v1/embeddings',
                              model='fixture-model', dimensions=3, api_key='fixture-private-key',
                              input_format='context-v1')
    monkeypatch.setenv('CZERO_RETRIEVAL_CONFIG_B64', base64.b64encode(json.dumps(value).encode()).decode())
    settings = load_settings()
    assert settings.embedding.dimensions == 3
    assert settings.embedding.api_key == 'fixture-private-key'
    assert 'fixture-private-key' not in repr(settings)
    monkeypatch.setenv('CZERO_SOURCE_DIR', str(tmp_path))
    # Standalone worker has no database until Worker invokes each handler with
    # its transaction; construction must load settings without network calls.
    registry = build_registry()
    assert registry.get('embedding.index') is not None
    store = registry.get('embedding.reindex').execute.__self__
    assert store.client.settings == settings.embedding
    assert store.client.settings.input_format == 'context-v1'
    assert (store.profile_id, store.fingerprint) == profile_identity(settings.embedding)


@pytest.mark.parametrize('corrupt', [False, True], ids=['disabled', 'corrupt'])
def test_unavailable_optional_settings_preserve_default_text_policy(monkeypatch, tmp_path, corrupt):
    value = 'broken' if corrupt else base64.b64encode(json.dumps(default_config()).encode()).decode()
    monkeypatch.setenv('CZERO_RETRIEVAL_CONFIG_B64', value)
    monkeypatch.setenv('CZERO_SOURCE_DIR', str(tmp_path))
    settings = load_settings()
    assert settings.embedding is None and settings.scorer is None
    assert settings.scorer_mode == 'off'
    assert settings.issue == ('retrieval_configuration_invalid' if corrupt else None)
    registry = build_registry()
    assert registry.get('embedding.index') is not None
    store = registry.get('embedding.reindex').execute.__self__
    assert store.client is None and store.profile_id is None and store.fingerprint is None
