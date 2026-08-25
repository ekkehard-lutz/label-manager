# Label Manager

Label Manager is a Home Assistant custom integration that copies labels assigned
to a device to the entities belonging to that device. It tracks inherited
labels separately so labels assigned directly to entities are preserved.

## Features

- Inherits device labels across all entities attached to the device.
- Preserves labels assigned manually to individual entities.
- Synchronizes an affected device when its labels change.
- Provides an optional daily full synchronization at a configurable time.
- Provides a **Synchronize labels** button for manual full synchronization.
- Reconciles deleted labels, entities, devices, and detached entities during a
  full synchronization.
- Uses native Home Assistant configuration, options, entity naming, and
  localization mechanisms.
- Includes English and German translations.

## How it works

Suppose a washing machine device has these labels:

```text
Device: Washing Machine
Labels:
  - Laundry
  - Energy monitoring

Entities:
  - sensor.washing_machine_power
  - sensor.washing_machine_energy
```

After synchronization, both entities have the `Laundry` and
`Energy monitoring` labels.

Label Manager distinguishes labels it inherited from labels assigned directly
to an entity. If `Important` was manually added to
`sensor.washing_machine_power`, that label remains even if device labels later
change. When `Laundry` is removed from the device, Label Manager removes the
inherited `Laundry` label from its entities but leaves `Important` untouched.

If an entity already has a label when the same label is added to its device,
Label Manager begins tracking that label as inherited. Removing it from the
device later therefore also removes it from the entity.

## Requirements

- Home Assistant `2026.8.0` or newer.
- HACS only when using the HACS installation method.

Label Manager has no additional Python package dependencies and does not
connect to an external service.

## Installation

### HACS custom repository

1. Open **HACS** in Home Assistant.
2. Open **Integrations**.
3. Open the menu and select **Custom repositories**.
4. Add `https://github.com/ekkehard-lutz/label-manager` as an
   **Integration** repository.
5. Search for **Label Manager** and install it.
6. Restart Home Assistant when prompted.

### Manual installation

1. Download or clone this repository.
2. Copy `custom_components/label_manager` to
   `/config/custom_components/label_manager` in your Home Assistant
   configuration directory.
3. Restart Home Assistant.

The resulting installation path must be:

```text
/config/custom_components/label_manager/manifest.json
```

## Configuration

After installation and restart:

1. Open **Settings → Devices & services**.
2. Select **Add integration**.
3. Search for and select **Label Manager**.
4. Complete the setup form.

Only one Label Manager configuration entry can be added. Setup creates the
integration and its manual synchronization button; it does not immediately run
a full synchronization.

To change synchronization settings, open Label Manager on the
**Devices & services** page and select **Configure**. The available options are:

- **Automatic daily synchronization** — enables or disables the daily full
  synchronization. It is enabled by default.
- **Synchronization time** — selects when the daily synchronization runs. The
  default is `03:00:00` in the Home Assistant system time zone.

Option changes take effect without restarting Home Assistant. The interface
uses Home Assistant's localization behavior automatically; Label Manager does
not have a separate language setting.

## Synchronization

### Device label changes

When labels are added to or removed from a device, Label Manager synchronizes
the entities currently attached to that device. New device labels are added to
those entities. Labels previously tracked as inherited are removed when they no
longer exist on the device.

### Automatic daily synchronization

When enabled, automatic synchronization performs a full synchronization of all
registered devices once per day at the configured time. Besides applying
current device labels, this run reconciles stale inherited-label tracking that
can remain after registry objects or labels are deleted.

### Manual synchronization

Label Manager creates a button entity named **Synchronize labels**. Press this
button in Home Assistant to run the same full synchronization immediately. The
button remains available when automatic daily synchronization is disabled.

## Cleanup and reconciliation

Every full synchronization checks Label Manager's inherited-label tracking
against Home Assistant's current registries. Obsolete tracking is discarded
for:

- deleted entities;
- deleted devices;
- entities no longer attached to a device; and
- deleted Home Assistant labels.

This cleanup changes only Label Manager's tracking of inherited labels. Labels
that were assigned directly to an entity and are not tracked as inherited are
not removed.

## Localization

Label Manager currently includes:

- English (`en`)
- German (`de`)

Configuration and options screens use Home Assistant's native localization
system. Translated entity names follow Home Assistant's normal entity
translation behavior. Changing an individual user's frontend language does not
necessarily rename an existing entity; its name may remain in the language Home
Assistant used when it originally created or resolved the entity.

## Updating

For a HACS installation, open Label Manager in HACS and install the available
update. Restart Home Assistant when prompted.

For a manual installation, replace
`/config/custom_components/label_manager` with the directory from the new
release, then restart Home Assistant. Do not remove the existing Home Assistant
configuration entry when performing a normal update.

## Removal

1. Open **Settings → Devices & services**.
2. Open Label Manager and remove its configuration entry.
3. If installed through HACS, uninstall Label Manager in HACS. For a manual
   installation, remove `/config/custom_components/label_manager`.
4. Restart Home Assistant.

Removing Label Manager stops future synchronization but does not remove labels
already present on entities. This includes labels that Label Manager previously
inherited. Remove those labels manually before or after uninstalling if they are
no longer wanted.

## Troubleshooting

- Press **Synchronize labels** to request an immediate full synchronization.
- Confirm that the label is assigned to the device, not only to another entity.
- Confirm that the entity is attached to the expected device in Home Assistant.
- Restart Home Assistant after installing or updating the integration.
- Check the Home Assistant logs for messages associated with `label_manager`.

If a problem persists, report it through
[GitHub Issues](https://github.com/ekkehard-lutz/label-manager/issues). Include
your Home Assistant version, Label Manager version, relevant logs, and steps to
reproduce the problem.

## License

Label Manager is licensed under the [MIT License](LICENSE).
