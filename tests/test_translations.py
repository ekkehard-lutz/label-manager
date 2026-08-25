"""Tests for Label Manager translation metadata."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from custom_components.label_manager.button import LabelManagerSyncButton
from custom_components.label_manager.const import CONF_AUTO_SYNC, CONF_SYNC_TIME

INTEGRATION_DIR = Path(__file__).parents[1] / "custom_components" / "label_manager"
TRANSLATIONS_DIR = INTEGRATION_DIR / "translations"


def _load_translation(language: str) -> dict[str, Any]:
    """Load a translation file as JSON."""
    with (TRANSLATIONS_DIR / f"{language}.json").open(encoding="utf-8") as file:
        return json.load(file)


def _leaf_keys(value: dict[str, Any], prefix: str = "") -> set[str]:
    """Return the dotted paths for all translation leaves."""
    keys: set[str] = set()

    for key, child in value.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(child, dict):
            keys.update(_leaf_keys(child, path))
        else:
            keys.add(path)

    return keys


def test_english_and_german_translation_keys_match() -> None:
    """Keep the English and German translation structures identical."""
    english = _load_translation("en")
    german = _load_translation("de")

    assert _leaf_keys(english) == _leaf_keys(german)


def test_flow_translation_keys_are_present() -> None:
    """Provide translations for every config and options flow field."""
    for language in ("en", "de"):
        translation = _load_translation(language)
        assert translation["config"]["step"]["user"]["title"]
        assert translation["config"]["step"]["user"]["description"]

        options = translation["options"]["step"]["init"]
        assert options["title"]
        assert options["description"]
        assert set(options["data"]) == {CONF_AUTO_SYNC, CONF_SYNC_TIME}
        assert set(options["data_description"]) == {
            CONF_AUTO_SYNC,
            CONF_SYNC_TIME,
        }


def test_button_translation_key_is_present() -> None:
    """Match the button translation metadata to the entity translation key."""
    button = LabelManagerSyncButton.__new__(LabelManagerSyncButton)
    translation_key = button.translation_key
    assert translation_key is not None

    for language in ("en", "de"):
        translation = _load_translation(language)
        assert translation["entity"]["button"][translation_key]["name"]


def test_custom_integration_does_not_use_strings_json() -> None:
    """Keep translations in custom-integration language files only."""
    assert not (INTEGRATION_DIR / "strings.json").exists()
