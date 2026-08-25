"""Tests for Label Manager label inheritance."""

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.core import Event
from homeassistant.helpers.device_registry import EVENT_DEVICE_REGISTRY_UPDATED

from custom_components.label_manager import label_sync
from custom_components.label_manager.label_sync import calculate_entity_labels


def test_new_device_label_is_inherited() -> None:
    """A new device label is added to the entity."""
    result = calculate_entity_labels(
        entity_labels=set(),
        device_labels={"Beleuchtung"},
        inherited_labels=set(),
    )

    assert result.entity_labels == {"Beleuchtung"}
    assert result.inherited_labels == {"Beleuchtung"}
    assert result.labels_to_add == {"Beleuchtung"}
    assert result.labels_to_remove == set()


def test_manual_entity_label_is_preserved() -> None:
    """Manual entity labels are preserved."""
    result = calculate_entity_labels(
        entity_labels={"Energie"},
        device_labels={"Beleuchtung"},
        inherited_labels=set(),
    )

    assert result.entity_labels == {"Energie", "Beleuchtung"}
    assert result.inherited_labels == {"Beleuchtung"}


def test_removed_device_label_is_removed() -> None:
    """An inherited label removed from the device is removed."""
    result = calculate_entity_labels(
        entity_labels={"Beleuchtung", "Energie"},
        device_labels=set(),
        inherited_labels={"Beleuchtung"},
    )

    assert result.entity_labels == {"Energie"}
    assert result.inherited_labels == set()
    assert result.labels_to_remove == {"Beleuchtung"}


def test_manual_label_becomes_inherited() -> None:
    """An existing entity label becomes inherited when the device gets it."""
    result = calculate_entity_labels(
        entity_labels={"Beleuchtung"},
        device_labels={"Beleuchtung"},
        inherited_labels=set(),
    )

    assert result.entity_labels == {"Beleuchtung"}
    assert result.inherited_labels == {"Beleuchtung"}
    assert result.labels_to_add == set()
    assert result.labels_to_remove == set()


def test_manually_readded_inherited_label_stays_inherited() -> None:
    """A manually re-added inherited label remains inherited."""
    result = calculate_entity_labels(
        entity_labels={"Beleuchtung"},
        device_labels={"Beleuchtung"},
        inherited_labels={"Beleuchtung"},
    )

    assert result.entity_labels == {"Beleuchtung"}
    assert result.inherited_labels == {"Beleuchtung"}


def test_only_removed_inherited_labels_are_removed() -> None:
    """Only obsolete inherited labels are removed."""
    result = calculate_entity_labels(
        entity_labels={"Beleuchtung", "Wohnzimmer", "Energie"},
        device_labels={"Wohnzimmer"},
        inherited_labels={"Beleuchtung", "Wohnzimmer"},
    )

    assert result.entity_labels == {"Wohnzimmer", "Energie"}
    assert result.inherited_labels == {"Wohnzimmer"}
    assert result.labels_to_add == set()
    assert result.labels_to_remove == {"Beleuchtung"}


def test_multiple_device_labels_are_inherited() -> None:
    """Multiple device labels are inherited."""
    result = calculate_entity_labels(
        entity_labels={"Energie"},
        device_labels={"Beleuchtung", "Wohnzimmer"},
        inherited_labels=set(),
    )

    assert result.entity_labels == {
        "Energie",
        "Beleuchtung",
        "Wohnzimmer",
    }
    assert result.inherited_labels == {
        "Beleuchtung",
        "Wohnzimmer",
    }


def test_manually_added_inherited_label_becomes_inherited() -> None:
    """A manually existing device label becomes inherited."""
    result = calculate_entity_labels(
        entity_labels={"Energie", "Beleuchtung"},
        device_labels={"Beleuchtung"},
        inherited_labels=set(),
    )

    assert result.entity_labels == {"Energie", "Beleuchtung"}
    assert result.inherited_labels == {"Beleuchtung"}
    assert result.labels_to_add == set()
    assert result.labels_to_remove == set()


def test_manually_restored_inherited_label_stays_inherited() -> None:
    """A manually restored inherited label remains inherited."""
    result = calculate_entity_labels(
        entity_labels={"Beleuchtung"},
        device_labels={"Beleuchtung"},
        inherited_labels={"Beleuchtung"},
    )

    assert result.entity_labels == {"Beleuchtung"}
    assert result.inherited_labels == {"Beleuchtung"}
    assert result.labels_to_add == set()
    assert result.labels_to_remove == set()


def test_removed_device_label_is_removed_from_entity() -> None:
    """A removed device label is removed from the entity."""
    result = calculate_entity_labels(
        entity_labels={"Energie", "Beleuchtung"},
        device_labels=set(),
        inherited_labels={"Beleuchtung"},
    )

    assert result.entity_labels == {"Energie"}
    assert result.inherited_labels == set()
    assert result.labels_to_add == set()
    assert result.labels_to_remove == {"Beleuchtung"}


def test_non_inherited_entity_label_is_not_removed() -> None:
    """A manually assigned entity label is preserved."""
    result = calculate_entity_labels(
        entity_labels={"Energie", "Beleuchtung"},
        device_labels=set(),
        inherited_labels=set(),
    )

    assert result.entity_labels == {"Energie", "Beleuchtung"}
    assert result.inherited_labels == set()
    assert result.labels_to_add == set()
    assert result.labels_to_remove == set()


def test_device_listener_syncs_on_label_change() -> None:
    """A device label change triggers synchronization."""

    hass = MagicMock()
    storage = MagicMock()

    with patch.object(hass.bus, "async_listen") as register_listener:
        from custom_components.label_manager.label_sync import (
            async_setup_device_listener,
        )

        register_listener.return_value = MagicMock()

        unsubscribe = asyncio.run(
            async_setup_device_listener(
                hass,
                storage,
            )
        )

        callback = register_listener.call_args.args[1]

        with patch(
            "custom_components.label_manager.label_sync.sync_device",
            new=AsyncMock(),
        ) as sync_device_mock:
            asyncio.run(
                callback(
                    Event(
                        EVENT_DEVICE_REGISTRY_UPDATED,
                        {
                            "device_id": "device_123",
                            "action": "update",
                            "changes": {
                                "labels": {
                                    "old": [],
                                    "new": ["Beleuchtung"],
                                }
                            },
                        },
                    )
                )
            )

            sync_device_mock.assert_awaited_once_with(
                hass,
                storage,
                "device_123",
            )

        assert unsubscribe is register_listener.return_value


def test_device_listener_ignores_non_label_change() -> None:
    """A device change without label changes is ignored."""

    hass = MagicMock()
    storage = MagicMock()

    with patch.object(hass.bus, "async_listen") as register_listener:
        from custom_components.label_manager.label_sync import (
            async_setup_device_listener,
        )

        register_listener.return_value = MagicMock()

        asyncio.run(
            async_setup_device_listener(
                hass,
                storage,
            )
        )

        callback = register_listener.call_args.args[1]

        with patch(
            "custom_components.label_manager.label_sync.sync_device",
            new=AsyncMock(),
        ) as sync_device_mock:
            asyncio.run(
                callback(
                    Event(
                        EVENT_DEVICE_REGISTRY_UPDATED,
                        {
                            "device_id": "device_123",
                            "action": "update",
                            "changes": {
                                "name": {
                                    "old": "Shelly",
                                    "new": "Shelly Dimmer",
                                }
                            },
                        },
                    )
                )
            )

            sync_device_mock.assert_not_awaited()


def test_device_label_replacement_is_applied() -> None:
    """A removed inherited label is replaced by a new device label."""

    result = calculate_entity_labels(
        entity_labels={"Energie", "Beleuchtung"},
        device_labels={"Beleuchtung innen"},
        inherited_labels={"Beleuchtung"},
    )

    assert result.entity_labels == {
        "Energie",
        "Beleuchtung innen",
    }

    assert result.inherited_labels == {
        "Beleuchtung innen",
    }

    assert result.labels_to_add == {
        "Beleuchtung innen",
    }

    assert result.labels_to_remove == {
        "Beleuchtung",
    }


@pytest.mark.asyncio
async def test_sync_all_devices(monkeypatch) -> None:
    """Synchronize all registered devices."""
    hass = MagicMock()
    storage = MagicMock()
    storage.async_save = AsyncMock()

    device_ids = {
        "device_123",
        "device_456",
        "device_789",
    }

    sync_device_mock = AsyncMock(return_value={})
    reconcile_storage_mock = MagicMock()

    monkeypatch.setattr(
        label_sync,
        "get_device_ids",
        lambda hass: device_ids,
    )

    monkeypatch.setattr(
        label_sync,
        "sync_device",
        sync_device_mock,
    )
    monkeypatch.setattr(
        label_sync,
        "reconcile_storage",
        reconcile_storage_mock,
    )

    result = await label_sync.sync_all_devices(
        hass,
        storage,
    )

    assert set(result) == device_ids

    assert sync_device_mock.await_count == 3

    sync_device_mock.assert_any_await(
        hass,
        storage,
        "device_123",
    )
    sync_device_mock.assert_any_await(
        hass,
        storage,
        "device_456",
    )
    sync_device_mock.assert_any_await(
        hass,
        storage,
        "device_789",
    )

    reconcile_storage_mock.assert_called_once_with(hass, storage)
    storage.async_save.assert_awaited_once()


def _setup_reconciliation_registries(
    monkeypatch,
    *,
    entities,
    devices,
    labels,
):
    """Set up registry mocks used by reconciliation tests."""
    entity_registry = MagicMock()
    entity_registry.async_get.side_effect = entities.get

    device_registry = MagicMock()
    device_registry.async_get.side_effect = devices.get

    label_registry = MagicMock()
    label_registry.labels = labels

    monkeypatch.setattr(label_sync.er, "async_get", lambda hass: entity_registry)
    monkeypatch.setattr(label_sync.dr, "async_get", lambda hass: device_registry)
    monkeypatch.setattr(label_sync.lr, "async_get", lambda hass: label_registry)

    return entity_registry


@pytest.mark.parametrize(
    ("entity", "devices"),
    [
        (None, {"device_123": object()}),
        (MagicMock(device_id="deleted_device"), {}),
        (MagicMock(device_id=None), {"device_123": object()}),
    ],
    ids=["deleted-entity", "deleted-device", "detached-entity"],
)
def test_reconcile_storage_removes_unreachable_entities(
    monkeypatch,
    entity,
    devices,
) -> None:
    """Remove storage for entities that normal device sync cannot reach."""
    hass = MagicMock()
    storage = MagicMock()
    storage.get_all_entities.return_value = {
        "light.test": {"lighting"},
    }
    _setup_reconciliation_registries(
        monkeypatch,
        entities={"light.test": entity},
        devices=devices,
        labels={"lighting": object()},
    )

    label_sync.reconcile_storage(hass, storage)

    storage.remove_entity.assert_called_once_with("light.test")
    storage.set_inherited_labels.assert_not_called()


def test_reconcile_storage_removes_deleted_label(monkeypatch) -> None:
    """Remove an entity entry when all inherited labels were deleted."""
    hass = MagicMock()
    storage = object.__new__(label_sync.LabelManagerStorage)
    storage._data = {
        "entities": {
            "light.test": {"inherited_labels": ["deleted_label"]},
        }
    }
    _setup_reconciliation_registries(
        monkeypatch,
        entities={"light.test": MagicMock(device_id="device_123")},
        devices={"device_123": object()},
        labels={},
    )

    label_sync.reconcile_storage(hass, storage)

    assert storage.get_all_entities() == {}


def test_reconcile_storage_preserves_valid_inherited_labels(monkeypatch) -> None:
    """Discard deleted label IDs while preserving valid inherited labels."""
    hass = MagicMock()
    storage = object.__new__(label_sync.LabelManagerStorage)
    storage._data = {
        "entities": {
            "light.test": {
                "inherited_labels": ["lighting", "deleted_label"],
            },
        }
    }
    entity_registry = _setup_reconciliation_registries(
        monkeypatch,
        entities={"light.test": MagicMock(device_id="device_123")},
        devices={"device_123": object()},
        labels={"lighting": object()},
    )

    label_sync.reconcile_storage(hass, storage)

    assert storage.get_all_entities() == {"light.test": {"lighting"}}
    entity_registry.async_update_entity.assert_not_called()


@pytest.mark.asyncio
async def test_sync_entity_preserves_manual_labels(monkeypatch) -> None:
    """Normal synchronization still preserves manually assigned labels."""
    hass = MagicMock()
    storage = MagicMock()
    entity = MagicMock(labels={"manual"})
    entity_registry = MagicMock()
    entity_registry.async_get.return_value = entity
    monkeypatch.setattr(label_sync.er, "async_get", lambda hass: entity_registry)
    monkeypatch.setattr(
        label_sync,
        "get_device_labels",
        lambda hass, device_id: {"inherited"},
    )
    storage.get_inherited_labels.return_value = set()

    result = await label_sync.sync_entity(
        hass,
        storage,
        "light.test",
        "device_123",
    )

    assert result.entity_labels == {"manual", "inherited"}
    entity_registry.async_update_entity.assert_called_once_with(
        "light.test",
        labels={"manual", "inherited"},
    )
    storage.set_inherited_labels.assert_called_once_with(
        "light.test",
        {"inherited"},
    )
