#!/usr/bin/env python3
"""Create and populate the Shulker Feeder project on Modrinth.

Usage:
    export MODRINTH_TOKEN=...
    python3 modrinth/publish.py --dry-run
    python3 modrinth/publish.py

The token needs these personal access token scopes:
    PROJECT_CREATE, PROJECT_WRITE, VERSION_CREATE, VERSION_WRITE (optional, for later edits)
"""

import argparse
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_API = "https://api.modrinth.com/v2"
USER_AGENT = "shulkerfeeder-publisher/1.0"


def load_json(name):
    with open(os.path.join(HERE, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


def multipart_body(fields, files):
    boundary = "----shulkerfeeder" + uuid.uuid4().hex
    out = bytearray()
    for name, value in fields.items():
        out.extend(f"--{boundary}\r\n".encode())
        out.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
        out.extend(str(value).encode("utf-8"))
        out.extend(b"\r\n")
    for name, filename, content_type, data in files:
        out.extend(f"--{boundary}\r\n".encode())
        out.extend(
            f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode()
        )
        out.extend(f"Content-Type: {content_type}\r\n\r\n".encode())
        out.extend(data)
        out.extend(b"\r\n")
    out.extend(f"--{boundary}--\r\n".encode())
    return bytes(out), f"multipart/form-data; boundary={boundary}"


class Api:
    def __init__(self, base_url, token):
        self.base_url = base_url.rstrip("/")
        self.token = token

    def request(self, method, path, *, json_body=None, data=None, content_type=None, query=None, expect_json=True):
        url = self.base_url + path
        if query:
            url += "?" + urllib.parse.urlencode(query)
        headers = {"User-Agent": USER_AGENT, "Authorization": self.token}
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        elif content_type:
            headers["Content-Type"] = content_type
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                raw = resp.read()
                status = resp.status
        except urllib.error.HTTPError as err:
            raw = err.read()
            raise RuntimeError(f"{method} {path} -> HTTP {err.code}: {raw.decode('utf-8', 'replace')}") from None
        if not raw:
            return None
        if expect_json:
            return json.loads(raw.decode("utf-8"))
        return raw

    def upload_icon(self, project_id, path, ext):
        data = open(path, "rb").read()
        ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
        self.request(
            "PATCH",
            f"/project/{project_id}/icon",
            data=data,
            content_type=ctype,
            query={"ext": ext},
        )

    def upload_gallery_image(self, project_id, item):
        path = os.path.join(HERE, item["file"])
        data = open(path, "rb").read()
        ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
        query = {
            "ext": item["ext"],
            "featured": str(item.get("featured", False)).lower(),
            "ordering": str(item.get("ordering", 0)),
        }
        if item.get("title"):
            query["title"] = item["title"]
        if item.get("description"):
            query["description"] = item["description"]
        self.request(
            "POST",
            f"/project/{project_id}/gallery",
            data=data,
            content_type=ctype,
            query=query,
        )

    def upload_version(self, project_id, payload, jar_path):
        jar = open(jar_path, "rb").read()
        filename = os.path.basename(jar_path)
        body, ctype = multipart_body(
            {"data": json.dumps(payload)},
            [("file", filename, "application/java-archive", jar)],
        )
        return self.request("POST", "/version", data=body, content_type=ctype)


def main():
    parser = argparse.ArgumentParser(description="Publish Shulker Feeder to Modrinth")
    parser.add_argument("--dry-run", action="store_true", help="validate local files and show the upload plan")
    parser.add_argument("--token", default=os.environ.get("MODRINTH_TOKEN", ""))
    parser.add_argument("--api", default=DEFAULT_API)
    parser.add_argument("--project-id", default=os.environ.get("MODRINTH_PROJECT_ID", ""))
    parser.add_argument("--no-submit", action="store_true", help="leave the project as a draft")
    args = parser.parse_args()

    project = load_json("project.json")
    gallery = load_json("gallery.json")
    cfg = load_json("versions.json")
    changelog = open(os.path.join(HERE, cfg["changelog_file"]), "r", encoding="utf-8").read().strip()
    icon_path = os.path.join(HERE, cfg["icon"])
    dist_dir = os.path.normpath(os.path.join(HERE, cfg["jar_dir"]))

    missing = []
    for rel in [cfg["icon"], *[g["file"] for g in gallery]]:
        if not os.path.isfile(os.path.join(HERE, rel)):
            missing.append(rel)
    version_files = []
    for mc in cfg["versions"]:
        jar_name = cfg["jar_template"].format(mc=mc)
        jar_path = os.path.join(dist_dir, jar_name)
        if not os.path.isfile(jar_path):
            missing.append(jar_path)
        version_files.append((mc, jar_path))

    print(f"Project: {project['title']} (slug: {project['slug']})")
    print(f"Short description ({len(project['description'])} chars): {project['description']}")
    print(f"Icon: {icon_path} ({os.path.getsize(icon_path) if os.path.exists(icon_path) else 0} bytes)")
    print(f"Gallery images: {len(gallery)}")
    print(f"Versions to upload: {len(version_files)}")
    for mc, jar_path in version_files:
        print(f"  {mc}: {os.path.basename(jar_path)} ({os.path.getsize(jar_path) if os.path.exists(jar_path) else 0} bytes)")

    if missing:
        print("Missing files:")
        for path in missing:
            print("  " + path)
        sys.exit(1)

    if args.dry_run:
        print("Dry run OK. No network requests made.")
        return

    token = args.token.strip()
    if not token:
        print("No token. Set MODRINTH_TOKEN (or pass --token).")
        sys.exit(2)
    # Modrinth API uses the personal access token directly in the Authorization header.
    if token.lower().startswith("bearer "):
        token = token[7:].strip()

    api = Api(args.api, token)

    try:
        me = api.request("GET", "/user")
        print(f"Token user: {me.get('username')} ({me.get('id')})")
    except RuntimeError as exc:
        print(f"Warning: could not read /user ({exc}). Continuing with project calls.")

    project_id = args.project_id.strip()
    id_file = os.path.join(HERE, ".project_id")
    if not project_id and os.path.isfile(id_file):
        project_id = open(id_file, "r", encoding="utf-8").read().strip()
    if not project_id:
        try:
            existing = api.request("GET", f"/project/{project['slug']}")
            if existing and existing.get("id"):
                print(
                    f"Slug {project['slug']!r} already belongs to project {existing['id']}. "
                    "Set --project-id to edit that project, or change the slug."
                )
                sys.exit(3)
        except RuntimeError as exc:
            if "HTTP 404" not in str(exc):
                raise

    if project_id:
        print(f"Using existing project {project_id}")
    else:
        body, ctype = multipart_body({"data": json.dumps(project)}, [])
        created = api.request("POST", "/project", data=body, content_type=ctype)
        project_id = created["id"]
        with open(id_file, "w", encoding="utf-8") as fh:
            fh.write(project_id + "\n")
        print(f"Created project: {project_id} ({created.get('slug')})")

    # Icon
    print("Uploading icon...")
    api.upload_icon(project_id, icon_path, cfg["icon_ext"])

    # Gallery
    current = api.request("GET", f"/project/{project_id}")
    existing_gallery = len(current.get("gallery") or [])
    if existing_gallery:
        print(f"Gallery already has {existing_gallery} image(s); skipping gallery upload.")
    else:
        for item in gallery:
            print(f"Uploading gallery image: {item.get('title')}")
            api.upload_gallery_image(project_id, item)

    # Versions
    existing_versions = api.request("GET", f"/project/{project_id}/version")
    existing_numbers = {v.get("version_number") for v in existing_versions}
    for mc, jar_path in version_files:
        version_number = cfg["version_number_template"].format(mc=mc)
        if version_number in existing_numbers:
            print(f"Version {version_number} already exists; skipping.")
            continue
        payload = {
            "project_id": project_id,
            "name": cfg["name_template"].format(mc=mc),
            "version_number": version_number,
            "changelog": changelog,
            "dependencies": [],
            "game_versions": [mc],
            "version_type": cfg["version_type"],
            "loaders": cfg["loaders"],
            "featured": False,
            "file_parts": ["file"],
            "primary_file": "file",
        }
        if cfg.get("environment"):
            payload["environment"] = cfg["environment"]
        print(f"Uploading version {version_number}...")
        try:
            created_version = api.upload_version(project_id, payload, jar_path)
        except RuntimeError as exc:
            if "environment" in str(exc) and cfg.get("environment"):
                print("  environment field rejected; retrying without it.")
                payload.pop("environment", None)
                created_version = api.upload_version(project_id, payload, jar_path)
            else:
                raise
        print(f"  -> {created_version.get('id')} ({created_version.get('version_number')})")

    if not args.no_submit:
        print("Submitting project for review...")
        try:
            api.request("PATCH", f"/project/{project_id}", json_body={"requested_status": "approved"})
        except RuntimeError as exc:
            print(f"Could not submit automatically: {exc}")
            print("You can submit it from the project's Modrinth dashboard instead.")
    final = api.request("GET", f"/project/{project_id}")
    print(f"Done. Project: {final.get('id')} status={final.get('status')} url=https://modrinth.com/mod/{final.get('slug')}")


if __name__ == "__main__":
    main()
