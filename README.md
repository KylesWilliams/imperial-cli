# Imperial CLI

[![CI](https://github.com/KylesWilliams/imperial-cli/actions/workflows/tests.yml/badge.svg)](https://github.com/KylesWilliams/imperial-cli/actions)

**v0.2.0 development preview · MIT · Python 3.10+**

Scaffold new Garry's Mod addons, check basic directory structure and create ordinary ZIP archives without dependencies.

```sh
python imperial_cli.py new my-addon
python imperial_cli.py validate my-addon
python imperial_cli.py package my-addon my-addon.zip
python -m unittest discover -s tests -v
```

Packaging includes recognized engine content directories, ignores hidden files and symlinks, and refuses existing output files. It does not detect secrets embedded in source or establish redistribution rights: inspect every archive before sharing. ZIP is not GMA; Steam Workshop publishing, Lua linting and engine validation are not implemented. CI is configured, game validation is pending.

Independent project; no private Imperial server files included.

## Realm-specific templates and preview

`python imperial_cli.py new my-addon --template client` creates a client-only autorun file. Use `server` for server-only initialization or `shared` (default) for both realms. Run `python imperial_cli.py list my-addon` to preview the exact relative paths and sizes selected for ZIP packaging. Review their contents for secrets and licensing before publishing. GMA/Workshop publishing remains future work.
