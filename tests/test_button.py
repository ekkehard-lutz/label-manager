from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.label_manager import button


@pytest.mark.asyncio
async def test_sync_button(monkeypatch) -> None:
    """Pressing the button synchronizes all devices."""
    hass = MagicMock()
    entry = MagicMock()
    storage = MagicMock()

    entry.entry_id = "entry_123"

    hass.data = {
        "label_manager": {
            "entry_123": {
                "storage": storage,
            }
        }
    }

    sync_all_devices_mock = AsyncMock()

    monkeypatch.setattr(
        button,
        "sync_all_devices",
        sync_all_devices_mock,
    )

    sync_button = button.LabelManagerSyncButton(
        hass,
        entry,
    )

    await sync_button.async_press()

    sync_all_devices_mock.assert_awaited_once_with(
        hass,
        storage,
    )


def test_sync_button_uses_entity_translation_key() -> None:
    """Use Home Assistant's translated entity-name mechanism."""
    hass = MagicMock()
    entry = MagicMock(entry_id="entry_123")

    sync_button = button.LabelManagerSyncButton(hass, entry)

    assert sync_button.has_entity_name is True
    assert sync_button.translation_key == "synchronize_labels"
