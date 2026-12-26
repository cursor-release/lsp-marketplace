# Cursor LSP Marketplace

In Cursor, open **Settings › Language Servers**, search for a language and click
**Install**. Each listing describes a language server that runs on your Mac and
can read your project files. Review the package source before installing.

| Language | npm package |
| --- | --- |
| [YAML](packages/yaml-language-server.json) | [yaml-language-server](https://www.npmjs.com/package/yaml-language-server) |
| [JSON and JSONC](packages/vscode-json-language-server.json) | [vscode-langservers-extracted](https://www.npmjs.com/package/vscode-langservers-extracted) |
| [HTML](packages/vscode-html-language-server.json) | [vscode-langservers-extracted](https://www.npmjs.com/package/vscode-langservers-extracted) |
| [CSS, SCSS and Less](packages/vscode-css-language-server.json) | [vscode-langservers-extracted](https://www.npmjs.com/package/vscode-langservers-extracted) |
| [Dockerfile and Containerfile](packages/docker-langserver.json) | [dockerfile-language-server-nodejs](https://www.npmjs.com/package/dockerfile-language-server-nodejs) |
| [Bash](packages/bash-language-server.json) | [bash-language-server](https://www.npmjs.com/package/bash-language-server) |

## Adding a server

1. Copy [the YAML entry](packages/yaml-language-server.json) to
   `packages/<id>.json`. Use a unique lowercase ID and a recognizable language name.
2. Map file extensions without dots to LSP language IDs. Set `command` to the
   executable provided by the package. The server must communicate over standard
   input and output. Supported `arguments` are `[]`, `["--stdio"]` and `["start"]`.
3. Pin one npm package to an exact stable release in `install.npm`, such as
   `["yaml-language-server@2.0.0"]`. Scoped packages are supported. Optional
   `settings` and `initializationOptions` must be JSON objects. Keep personal
   paths, credentials and project data out of the manifest.
4. Verify the package works with npm lifecycle scripts disabled. Test a file
   in Cursor using **+** in **Language Servers** to import your manifest locally.
   Check a feature such as hover, error reporting or jump to definition.
5. Generate the index using Python 3, then verify it.

   ```sh
   python3 scripts/build.py
   python3 scripts/build.py --check
   ```

6. Submit a pull request with the entry and the generated [index.json](index.json).
   Include the upstream source, supported Node.js versions and your test result.
   After review and merge, users can refresh the marketplace without updating Cursor.

## Updating a server

Keep its ID stable, update the pinned version, repeat the checks and submit both
files. The pull request check validates the catalog without installing any servers.
Reviewers should verify the npm publisher, executable, startup arguments, version
and default settings before merging. Only the direct dependency is pinned.
