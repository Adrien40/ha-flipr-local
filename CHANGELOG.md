# Flipr Local - Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.2.6] — 2026-12-31

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🐛 Bug fixes
- **Reconfigure flow**: replacing a probe with a different MAC address now migrates existing entity unique IDs, updates the existing device identifiers/connections (avoiding duplicate devices and orphaned entities), and copies stored settings (such as TAC, TH, and TDS) to the new address.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.2.5] — 2026-12-30

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🐛 Bug fixes
- **Reconfigure flow**: replacing a probe with a newly discovered one no longer aborts with `already_in_progress` when its Bluetooth discovery flow is pending.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.2.4] — 2026-12-29

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🐛 Bug fixes
- **Config flow**: manual MAC entry now always sets the entry's unique ID (preventing duplicates and repeated discovery prompts), and adding an already-discovered probe via *Add integration* no longer aborts with `already_in_progress`.

### 🧰 Maintenance
- Added `categories` and `connectivity` metadata to `manifest.json`.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.2.3] — 2026-12-16

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🐛 Bug fixes
- **Manual Bluetooth setup**: probes that don't broadcast their name now appear in the discovered devices list (without duplicates).
- **Repairs**: deleting the integration now also clears any "unreachable probe" warning.
- **New Analysis button**: fixed an edge case that could leave the button stuck if the integration was removed mid-press.

### 🧰 Maintenance
- Uses standard Home Assistant units (and marks the diagnostic battery voltage sensor as a voltage entity).
- General code and translation cleanup.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.2.2] — 2026-10-21

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🧰 Maintenance
- Typing: compatibility with the latest Home Assistant, which now relies on `probatio` instead of `voluptuous` for its schemas, and which moved `BinarySensorDeviceClass`. `mypy --strict` passes again. Older Home Assistant versions keep working through a fallback import.

### 📚 Documentation
- New **[Dashboard Example](docs/dashboard_example.md)** page with the full YAML of the dashboard shown in the README (title with badges, graphs, and a compact variant), linked from the README.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.2.1] — 2026-09-28

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🧰 Maintenance
- The manifest now declares the `platinum` quality scale (`quality_scale.yaml` already documented every rule). New tests keep the manifest, the quality scale file and the changelogs consistent.
- Tests: the two scheduling tests no longer depend on the time of day (they could fail at random when a slot was less than 10 seconds away); 8 more tests (508 in total), `config_flow.py` fully covered.
- Comments and docstrings in the repository are now in English.

### 📚 Documentation
- README: the CI badges now point to the real repository.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.2.0] — 2026-09-28

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

This release brings analyses scheduled on fixed time slots, a **Raw ORP** diagnostic sensor and a much more solid foundation: strict typing, a modular code base and a test suite of over 450 tests.

It also removes the estimated chlorine sensors, which could not be made reliable. See the breaking changes below.

### 🚨 Breaking changes
- **Home Assistant 2026.3.0 or newer** (`hacs.json`), the first release running on Python 3.14.
- Sensors **Estimated Free Chlorine** and **Active Chlorine (HOCl)**:
  - ORP (mV) reflects oxidising capacity, not concentration (ppm); the formula capped at 415 mV and reported false positive chlorine readings below that point.
  - Stabilizer (CyA) multipliers were arbitrary and unvalidated.
  - Monitor ORP against your **Alert Thresholds** and use a test kit for actual chlorine concentration.

### ✨ New features
- **Raw ORP (mV)** diagnostic sensor to calibrate the probe against a reference solution before offset application.
- Scheduled analyses aligned to fixed time slots (**Analysis Interval** + **Reference Time**) instead of a rolling interval.
- **Reference Time** entity (default 08:00) and updated **Analysis Interval**, both configurable from the new **Synchronization** options section.
- Enriched `DeviceInfo`: Bluetooth MAC connection and serial number from the advertisement name (e.g. `F3A12BC`, fallback to MAC).
- Automatic cleanup of the two retired chlorine entities during config entry migration (1.1 → 1.2), so they do not stay *unavailable* forever.

### 🚀 Enhancements
- Diagnostic sensors disabled by default: **Raw pH (mV)**, **Raw ORP (mV)**, **Raw Factory pH**, **Battery Voltage (mV)**, and **Raw Hex Frame** (can be enabled manually).
- Bluetooth signal sensor (**Bluetooth Signal** / RSSI): becomes *unavailable* when out of range instead of holding its last value.
- **New Analysis** button: attempts connection even without a recent advertisement and consumes the request immediately.
- Code quality: enforced strict typing (`mypy --strict`) and CI test coverage > 95%.
- Resuming **Automatic Analyses** no longer forces an immediate analysis: the next one runs at the next scheduled slot (use **New Analysis** to measure right away).

### 🐛 Bug fixes
- Added a 10s timeout (`TIMEOUT_GATT_OP`) on `start_notify`, `stop_notify`, `disconnect`, and Start Max direct read.
- BLE notification queue overflow handling moved to properly catch `QueueFull`.
- Fixed infinite retry loop on invalid frames by preserving the retry counter.
- Preserved CyA value when updating unrelated settings in options flow.
- Completed coordinator `async_shutdown` to properly cancel background tasks.
- Added missing calibration translations and removed duplicate keys in `nl.json` and `pt-br.json`.
- Handled non-numeric inputs gracefully in `validate_calibration`.
- Prevented restored startup data from reinjecting legacy chlorine values.
- Reset `is_connected` state between cycles in BLE unit tests.

### 🛡️ Hardening
- Degenerate pH calibrations (flat slope) fall back to factory defaults instead of stalling.
- Calculated pH values outside 0–14 report as *unknown*.
- Rejection of NaN and infinite inputs for **Langelier Saturation Index** and **Equilibrium pH**.

### 🧰 Maintenance
- Modular architecture: `coordinator.py`, `frame.py`, `model.py`, `validation.py`, `chemistry.py`.
- Test suite completely overhauled (> 450 unit and property-based tests).
- CI workflow: automated pytest, coverage checks, and Ruff linting for Python 3.14.

### 📚 Documentation
- `README.md` / `README.fr.md`: documented chlorine removal, **Raw ORP**, use cases, and limitations.
- `calibration_help.md` / `calibration_help.fr.md`: dual-language guide, ORP offset instructions, and diagnostic entity activation notes.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.1.0] — 2026-05-12

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### ✨ New features
- Support for Flipr Start Max model.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.0.0] — 2026-04-19

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### ✨ New features
- Initial official stable release.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬
