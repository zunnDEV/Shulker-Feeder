# Modrinth publishing

Files used to publish Shulker Feeder on Modrinth.

- `project.json` - project metadata and long description
- `versions.json` - version naming and jar mapping
- `gallery.json` - titles, descriptions, and ordering for the two gallery images
- `gallery/` - gallery images (provided by the project owner)
- `icon.png` - 512x512 icon (154 KB, under Modrinth's 256 KiB limit)
- `changelog.md` - initial release notes
- `publish.py` - creates the project, uploads icon, gallery, and all 13 version files

The project slug is `shulker-feeder`. The unrelated mod that already used the name Shulker Loader is left alone.

## Run

Create a Modrinth personal access token with `PROJECT_CREATE`, `PROJECT_WRITE`, and `VERSION_CREATE` scopes, then:

```bash
python3 modrinth/publish.py --dry-run
export MODRINTH_TOKEN=your_token_here
python3 modrinth/publish.py
```

The script is safe to re-run: it saves the created project ID in `.project_id`, skips existing versions, and does not re-upload gallery images when the gallery is not empty.

License is set to MIT. Change `license_id` in `project.json` before publishing if you want a different license.
