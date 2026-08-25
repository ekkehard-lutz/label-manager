# Changelog

## 1.0.0

### Initial stable release

- Inherits device labels onto the entities belonging to each device while
  preserving labels assigned manually to individual entities.
- Updates inherited labels when device labels change.
- Supports optional daily full synchronization at a configurable time and
  manual full synchronization through the **Synchronize labels** button entity.
- Reconciles obsolete inherited-label tracking for deleted labels, entities,
  devices, and entities detached from devices.
- Uses native Home Assistant configuration and options flows.
- Provides English and German localization through Home Assistant's native
  translation system.
- Supports installation through HACS as a custom repository or by copying the
  integration manually.
