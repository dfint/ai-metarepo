# ai-metarepo

A shared workspace for contributors and coding agents working on the dfint
Dwarf Fortress localization project.

Inspired by the [Hexlet AI metarepository](https://github.com/hexlet-boilerplates/ai-metarepo).

## Quick start

Install Git and [mise](https://mise.jdx.dev/installing-mise.html) 2026.12.3 or
later. You need GitHub access to the private metarepository.

```sh
git clone https://github.com/dfint/ai-metarepo.git
cd ai-metarepo
mise trust
mise run clone
```

The task clones missing repositories into `repos/`, leaves existing checkouts
at their current commits, and skips checkouts with local changes. Start your
coding agent from the metarepository root. See [AGENTS.md](AGENTS.md) for the
workspace instructions.

## Repository map

| Repository | Purpose |
| --- | --- |
| [.github](https://github.com/dfint/.github) | Maintains the dfint organization profile on GitHub. |
| [dfint.github.io](https://github.com/dfint/dfint.github.io) | Hosts the project's multilingual website. |
| [installer](https://github.com/dfint/installer) | Installs and updates Dwarf Fortress localizations. |
| [package-build](https://github.com/dfint/package-build) | Builds localization packages for manual installation. |
| [df-steam-hook-rs](https://github.com/dfint/df-steam-hook-rs) | Replaces game text at runtime using CSV dictionaries. |
| [update-data](https://github.com/dfint/update-data) | Provides update data for the installer. |
| [autobuild](https://github.com/dfint/autobuild) | Builds CSV translation dictionaries for the runtime hook. |
| [translations-backup](https://github.com/dfint/translations-backup) | Backs up translations from Transifex and supplies input to autobuild. |
| [df-translation-library](https://github.com/dfint/df-translation-library) | Provides Zig tools for extracting and applying translations. |
| [alternative-encodings](https://github.com/dfint/alternative-encodings) | Provides custom character encodings for localization. |
| [df-font-generator](https://github.com/dfint/df-font-generator) | Generates bitmap fonts for different character encodings. |
| [df-translation-toolkit](https://github.com/dfint/df-translation-toolkit) | Converts Dwarf Fortress text between formats and prepares it for use in the game. |
| [dfint64_patch](https://github.com/dfint/dfint64_patch) | Never finished and discontinued text patcher for 64-bit Dwarf Fortress executables. |
| [stringdumps](https://github.com/dfint/stringdumps) | Stores dumps of strings extracted from the Dwarf Fortress executable. |
| [pypi-index](https://github.com/dfint/pypi-index) | Hosts the organization's Python package index. |

### Optional repositories

Run `mise -E extras run clone` to include these repositories.

| Repository | Purpose |
| --- | --- |
| [search_offsets](https://github.com/dfint/search_offsets) | Searches executable files for binary patterns and their offsets. |
| [csv-bisect-gui](https://github.com/dfint/csv-bisect-gui) | Helps isolate problematic strings in CSV translation dictionaries. |
| [changetext-py](https://github.com/dfint/changetext-py) | Provides Python tools for improving Dwarf Fortress's Russian translation. |
| [interactive_notebooks](https://github.com/dfint/interactive_notebooks) | Contains marimo notebooks for preparing translation files. |
