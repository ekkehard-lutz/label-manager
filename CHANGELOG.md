# Changelog

This changelog records the meaningful milestones in the Label Manager `0.1.x`
release series. Release dates are omitted because they are not recorded
consistently in the local repository history.

## 0.1.4

### Added

- Added English and German localization through Home Assistant's native
  custom-integration translation system.
- Added localized entity metadata for the manual **Synchronize labels** button.
- Added structural tests for translation parity, flow metadata, and entity
  translation keys.

### Changed

- Moved user-facing configuration, options, and entity text to extensible
  per-language translation files.
- Reworked the README as end-user installation, configuration, synchronization,
  removal, and troubleshooting documentation.

## 0.1.3

### Added

- Added full-synchronization reconciliation for deleted labels, deleted
  entities, deleted devices, and entities detached from devices.

## 0.1.2

### Changed

- Removed unused placeholder modules and simplified the integration without
  changing label-inheritance behavior.

## 0.1.1

### Added

- Added manual full synchronization through a button entity.
- Added optional automatic daily synchronization with a configurable time.
- Added integration options for enabling and scheduling daily synchronization.

## 0.1.0

### Added

- Introduced the Label Manager custom integration.
- Added device-to-entity label inheritance.
- Added synchronization in response to device label changes.
- Added tracking that preserves independently assigned entity labels when
  inherited labels are removed from a device.
