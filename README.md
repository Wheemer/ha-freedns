<div align="center">

<h1>
  <img src="https://raw.githubusercontent.com/Wheemer/ha-freedns/main/custom_components/freedns/icon.svg" width="64" alt="FreeDNS icon" align="center">
  FreeDNS
</h1>

### UI setup for FreeDNS dynamic DNS in Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-CUSTOM-FD7E14?style=for-the-badge&logo=home-assistant&logoColor=white&labelColor=555555)](https://github.com/hacs/integration)
[![Home Assistant 2025.12.0+](https://img.shields.io/badge/HOME%20ASSISTANT-2025.12.0%2B-41BDF5?style=for-the-badge&logo=home-assistant&logoColor=white&labelColor=555555)](https://www.home-assistant.io/)
[![Latest release](https://img.shields.io/github/v/release/Wheemer/ha-freedns?style=for-the-badge&logo=github&logoColor=white&label=RELEASE&labelColor=555555&color=22C55E)](https://github.com/Wheemer/ha-freedns/releases/latest)
[![License: Apache-2.0](https://img.shields.io/badge/LICENSE-Apache--2.0-64748B?style=for-the-badge&labelColor=555555)](LICENSE)

</div>

FreeDNS brings Home Assistant's built-in FreeDNS dynamic DNS updater into the UI. The original integration is configured with `configuration.yaml`; this custom component keeps the same `freedns` domain and adds config-flow setup, reconfiguration, options, YAML import, and a repair reminder to remove old YAML after migration.

> [!WARNING]
> This custom component intentionally overrides Home Assistant's built-in `freedns` integration. Use it if you want FreeDNS setup from **Settings > Devices & services** before the UI flow is available in Home Assistant Core.

## Changelog At A Glance

| Release | Highlights |
| --- | --- |
| **v0.1.0** | First custom release with UI setup, one FreeDNS config entry, token or full update URL support, YAML import, reconfigure, and an update-interval option. |

Core features include:

- **UI setup:** add FreeDNS from **Settings > Devices & services > Add integration**.
- **Credential choices:** use either a FreeDNS V1 access token or the full FreeDNS update URL.
- **Single entry:** one FreeDNS updater per Home Assistant instance, matching the existing built-in integration's practical behavior.
- **YAML import:** existing `freedns:` YAML is imported automatically on startup.
- **YAML cleanup reminder:** after import, Home Assistant shows a Repair issue telling you to remove the old YAML block.
- **Reconfigure:** update the credential later from the integration page.
- **Options:** change the update interval from the UI.

## Install

[![Open your Home Assistant instance and add this repository to HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Wheemer&repository=ha-freedns&category=integration)

If the button does not work, add `Wheemer/ha-freedns` to HACS manually as a custom integration repository.

Restart Home Assistant once after installing so the custom integration is loaded.

## Config

Open **Settings > Devices & services > Add integration**, search for **FreeDNS**, and choose one credential type:

- **Access token:** the FreeDNS V1 token used with `https://freedns.afraid.org/dynamic/update.php`
- **Full update URL:** the complete FreeDNS update URL from your FreeDNS account

FreeDNS update credentials are treated as password-style fields in the UI because both token and URL forms contain a secret.

After setup, open **Settings > Devices & services > FreeDNS > Configure** to change the credential. Open **Options** to change the update interval.

## YAML Migration

If you already have FreeDNS configured in `configuration.yaml`, leave it in place for the first startup after installing this custom component:

```yaml
freedns:
  access_token: !secret freedns_access_token
  scan_interval:
    minutes: 10
```

or:

```yaml
freedns:
  url: !secret freedns_update_url
```

On startup, the integration imports the YAML into a config entry automatically. After the import succeeds, Home Assistant shows a Repair issue asking you to remove the old `freedns:` YAML block and restart.

The integration does not edit `configuration.yaml` automatically. That keeps comments, includes, secrets, package layouts, and manually formatted YAML safe.

## Notes

This repository is intended as a practical custom-component bridge for a small built-in integration that still requires YAML. The code follows the same update behavior as Home Assistant's built-in FreeDNS integration:

- `"has not changed"` responses are treated as successful updates.
- FreeDNS responses without `"ERROR"` are treated as successful updates.
- `"Invalid update URL"` responses are treated as invalid credentials.
- Other FreeDNS error responses are treated as update failures.

## Development

The integration lives in `custom_components/freedns`.

Useful local checks:

```bash
python -m compileall custom_components/freedns
```

The initial custom release is adapted from Home Assistant Core's Apache-2.0 FreeDNS integration and keeps the same license.
