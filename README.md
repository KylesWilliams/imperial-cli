# Imperial CLI

[![CI](https://github.com/KylesWilliams/imperial-cli/actions/workflows/tests.yml/badge.svg)](https://github.com/KylesWilliams/imperial-cli/actions)

**v0.3.0 development preview · MIT · Python 3.10+**

Scaffold new Garry's Mod addons, check basic directory structure and create ordinary ZIP archives without dependencies.

```sh
python imperial_cli.py new my-addon
python imperial_cli.py validate my-addon
python imperial_cli.py package my-addon my-addon.zip
python -m unittest discover -s tests -v
```

Packaging includes recognized engine content directories, ignores hidden files and symlinks, and refuses existing output files. It does not detect secrets embedded in source or establish redistribution rights: inspect every archive before sharing. ZIP is not GMA; use the separate gma command. Steam Workshop publishing, Lua linting and engine validation are not implemented. CI is configured, game validation is pending.

Independent project; no private Imperial server files included.

## Realm-specific templates and preview

`python imperial_cli.py new my-addon --template client` creates a client-only autorun file. Use `server` for server-only initialization or `shared` (default) for both realms. Run `python imperial_cli.py list my-addon` to preview the exact relative paths and sizes selected for ZIP packaging. Review their contents for secrets and licensing before publishing. Steam Workshop publishing remains future work.

## Local GMA packaging

`python imperial_cli.py gma my-addon my-addon.gma --gmad "C:/path/to/GarrysMod/bin/gmad.exe" --title "My addon" --type tool --tag roleplay`

Uses a trusted, user-selected installed GMad binary, copies selected files to a temporary staging directory, generates UTF-8 addon.json, and runs GMad's normal create command without bypassing its whitelist. Existing output files are not overwritten. Only the GMAD header is checked; this is not full archive validation. Preview selected files with the list command before packaging. Never package secrets or content you lack redistribution rights for. The command does not upload anything to Steam. The supported content directories are the same limited set as ZIP packaging. Tests mock GMad; actual Windows/Linux GMad compatibility is unverified.

Reference: https://wiki.facepunch.com/gmod/Workshop_Addon_Creation
