from pathlib import Path, PurePosixPath
import hashlib
import re
import shutil
import zipfile
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
SITE = REPO_ROOT / "site"
ADDON_ID = "skin.nova.netflix"
REPOSITORY_ID = "repository.nova"
REPOSITORY_VERSION = "1.0.3"
BASE_URL = "https://skinmteam.github.io/skin.nova/skin.nova.netflix/repository.nova/"

# Always start with a clean site, so retired ZIPs cannot remain in the listing.
if SITE.exists():
    shutil.rmtree(SITE)
SITE.mkdir(parents=True)

for asset in (ROOT / "icon.png", ROOT / "fanart.jpg"):
    with Image.open(asset) as image:
        image.verify()

skin_manifest = ET.parse(ROOT / "addon.xml").getroot()
if skin_manifest.attrib.get("id") != ADDON_ID:
    raise SystemExit(f"Unexpected skin add-on ID: {skin_manifest.attrib.get('id')}")
skin_extension = skin_manifest.find("extension[@point='xbmc.gui.skin']")
if skin_extension is None:
    raise SystemExit("Skin manifest is missing xbmc.gui.skin")
if "default" in skin_extension.attrib:
    raise SystemExit("Kodi skin extension does not accept the 'default' attribute")
if skin_extension.attrib.get("defaultresolution") != "1080i":
    raise SystemExit("Skin must use its actual 1080i resolution folder")
gui_import = skin_manifest.find("requires/import[@addon='xbmc.gui']")
if gui_import is None or gui_import.attrib.get("version") != "5.14.0":
    raise SystemExit("This compatibility release must require xbmc.gui 5.14.0 (Kodi Leia ABI)")
if not (ROOT / "language/resource.language.en_gb/strings.po").is_file():
    raise SystemExit("Kodi skin must include the default en_GB language strings")
with Image.open(ROOT / "icon.png") as icon:
    if icon.size not in ((256, 256), (512, 512)):
        raise SystemExit(f"Kodi add-on icon must be 256x256 or 512x512, got {icon.size}")
SKIN_VERSION = skin_manifest.attrib["version"]


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def write_md5(path: Path) -> Path:
    checksum = Path(str(path) + ".md5")
    checksum.write_text(md5(path), encoding="ascii")
    return checksum


def zip_addon_folder(source_folder: Path, destination: Path, addon_id: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
        for file in sorted(source_folder.rglob("*")):
            if file.is_file():
                relative = file.relative_to(source_folder)
                archive.write(
                    file,
                    (PurePosixPath(addon_id) / PurePosixPath(relative.as_posix())).as_posix(),
                )


def verify_addon_zip(package: Path, addon_id: str, version: str) -> None:
    if not package.is_file():
        raise SystemExit(f"Missing ZIP: {package}")
    with zipfile.ZipFile(package) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"Corrupt ZIP member: {bad}")
        files = [name for name in archive.namelist() if not name.endswith("/")]
        roots = {PurePosixPath(name).parts[0] for name in files}
        if roots != {addon_id}:
            raise SystemExit(f"{package.name}: wrong top-level folder: {roots}")
        manifest_path = f"{addon_id}/addon.xml"
        if manifest_path not in files:
            raise SystemExit(f"{package.name}: missing {manifest_path}")
        manifest = ET.fromstring(archive.read(manifest_path))
        if manifest.attrib.get("id") != addon_id:
            raise SystemExit(f"{package.name}: wrong add-on ID")
        if manifest.attrib.get("version") != version:
            raise SystemExit(f"{package.name}: version does not match addon.xml")
        for name in files:
            if name.lower().endswith(".xml"):
                ET.fromstring(archive.read(name))
    if Path(str(package) + ".md5").read_text(encoding="ascii").strip() != md5(package):
        raise SystemExit(f"{package.name}: MD5 mismatch")
    print(f"ZIP and MD5 OK: {package.name}")


# Build the complete skin ZIP in the top-level Pages folder.
skin_zip_name = f"{ADDON_ID}-{SKIN_VERSION}.zip"
skin_zip = SITE / skin_zip_name
with zipfile.ZipFile(skin_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
    for file in sorted(ROOT.rglob("*")):
        if not file.is_file():
            continue
        relative = file.relative_to(ROOT)
        if relative.parts[0] == "tools" or file.name == "README.md":
            continue
        archive.write(file, (PurePosixPath(ADDON_ID) / PurePosixPath(relative.as_posix())).as_posix())
write_md5(skin_zip)
verify_addon_zip(skin_zip, ADDON_ID, SKIN_VERSION)

# Build the Kodi repository's datadir structure:
# datadir/addon.id/addon.id-version.zip
repository_data = SITE / ADDON_ID / "repository.nova"
skin_data = repository_data / ADDON_ID
skin_data.mkdir(parents=True, exist_ok=True)
shutil.copy2(skin_zip, skin_data / skin_zip.name)
shutil.copy2(Path(str(skin_zip) + ".md5"), Path(str(skin_data / skin_zip.name) + ".md5"))
for name in ("icon.png", "fanart.jpg"):
    shutil.copy2(ROOT / name, skin_data / name)
changelog = ROOT / "changelog.txt"
if changelog.exists():
    shutil.copy2(changelog, skin_data / f"changelog-{SKIN_VERSION}.txt")

# Valid Kodi repository manifest. <requires> belongs under <addon>, outside
# the repository extension; the extension itself wraps one <dir> block.
repository_manifest_text = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<addon id="{REPOSITORY_ID}" name="Nova Repository" version="{REPOSITORY_VERSION}" provider-name="skinmteam">
  <requires>
    <import addon="xbmc.addon" version="12.0.0"/>
  </requires>
  <extension point="xbmc.addon.repository" name="Nova Repository">
    <dir>
      <info compressed="false">{BASE_URL}addons.xml</info>
      <checksum>{BASE_URL}addons.xml.md5</checksum>
      <datadir zip="true">{BASE_URL}</datadir>
      <artdir>{BASE_URL}</artdir>
    </dir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="pt_BR">Repositório Nova para Kodi</summary>
    <description lang="pt_BR">Distribui e atualiza a skin Nova Netflix-style para Kodi 18 Leia ou posterior.</description>
    <platform>all</platform>
    <license>GPL-2.0-or-later</license>
    <website>https://github.com/skinmteam/skin.nova</website>
    <source>https://github.com/skinmteam/skin.nova</source>
    <assets>
      <icon>icon.png</icon>
      <fanart>fanart.jpg</fanart>
    </assets>
  </extension>
</addon>
"""
repository_folder = repository_data / REPOSITORY_ID
repository_folder.mkdir(parents=True, exist_ok=True)
(repository_folder / "addon.xml").write_text(repository_manifest_text, encoding="utf-8")
for name in ("icon.png", "fanart.jpg"):
    shutil.copy2(ROOT / name, repository_folder / name)

repository_zip_name = f"{REPOSITORY_ID}-{REPOSITORY_VERSION}.zip"
repository_zip = SITE / repository_zip_name
zip_addon_folder(repository_folder, repository_zip, REPOSITORY_ID)
write_md5(repository_zip)
verify_addon_zip(repository_zip, REPOSITORY_ID, REPOSITORY_VERSION)

repository_zip_in_datadir = repository_folder / repository_zip_name
shutil.copy2(repository_zip, repository_zip_in_datadir)
shutil.copy2(Path(str(repository_zip) + ".md5"),
             Path(str(repository_zip_in_datadir) + ".md5"))

# The master feed advertises the repository itself and the skin.
repository_manifest = ET.parse(repository_folder / "addon.xml").getroot()
skin_manifest = ET.parse(ROOT / "addon.xml").getroot()
addons = ET.Element("addons")
addons.append(repository_manifest)
addons.append(skin_manifest)
ET.indent(addons, space="  ")
addons_path = repository_data / "addons.xml"
addons_bytes = ET.tostring(addons, encoding="UTF-8", xml_declaration=True)
addons_path.write_bytes(addons_bytes)
(repository_data / "addons.xml.md5").write_text(
    hashlib.md5(addons_bytes).hexdigest(), encoding="ascii"
)

for name in ("icon.png", "fanart.jpg"):
    shutil.copy2(ROOT / name, repository_data / name)

# Kodi's HTTPDirectory parser matches an item only when the link text matches
# the href path. Use an Apache-style directory index with exact matching names.
index_html = f"""<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">
<html>
<head><title>Index of /</title></head>
<body>
<h1>Index of /</h1>
<ul>
<li><a href="{repository_zip_name}">{repository_zip_name}</a></li>
<li><a href="{skin_zip_name}">{skin_zip_name}</a></li>
</ul>
</body>
</html>
"""
(SITE / "index.html").write_text(index_html, encoding="utf-8")

kodi_anchor = re.compile(
    r'<a href="([^"]*)"[^>]*>\s*(.*?)\s*</a>(.+?)(?=<a|</tr|$)',
    re.IGNORECASE | re.DOTALL,
)
matches = kodi_anchor.findall(index_html)
visible_files = []
for href, label, _metadata in matches:
    href = href.strip()
    label = re.sub(r"\s+", " ", label).strip()
    if href != label:
        raise SystemExit(f"Kodi ignores link with mismatched label: {href!r} != {label!r}")
    target = SITE / href
    if not target.is_file() or target.suffix.lower() != ".zip":
        raise SystemExit(f"Kodi link is not a real ZIP file: {href}")
    visible_files.append(href)

expected = {repository_zip_name, skin_zip_name}
if set(visible_files) != expected or len(visible_files) != 2:
    raise SystemExit(f"Expected exactly two Kodi-readable ZIP links; got {visible_files}")

feed_root = ET.parse(addons_path).getroot()
feed_versions = {addon.attrib.get("id"): addon.attrib.get("version")
                 for addon in feed_root.findall("addon")}
if feed_versions.get(REPOSITORY_ID) != REPOSITORY_VERSION:
    raise SystemExit("Repository version is missing or wrong in addons.xml")
if feed_versions.get(ADDON_ID) != SKIN_VERSION:
    raise SystemExit("Skin version is missing or wrong in addons.xml")
if hashlib.md5(addons_path.read_bytes()).hexdigest() != (
    repository_data / "addons.xml.md5"
).read_text(encoding="ascii").strip():
    raise SystemExit("addons.xml MD5 mismatch")

verify_addon_zip(skin_data / skin_zip.name, ADDON_ID, SKIN_VERSION)
verify_addon_zip(repository_folder / repository_zip_name, REPOSITORY_ID, REPOSITORY_VERSION)

for xml_file in SITE.rglob("*.xml"):
    ET.parse(xml_file)

print("Kodi HTTP directory listing OK: two matching links point to real ZIP files.")
print(f"Repository ZIP: {repository_zip}")
print(f"Skin ZIP: {skin_zip}")
print(f"Kodi feed: {addons_path}")
