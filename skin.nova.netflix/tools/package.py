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
WORK = SITE / ".build"
ADDON_ID = "skin.nova.netflix"
REPOSITORY_ID = "repository.nova"
REPOSITORY_VERSION = "1.0.4"
BASE_URL = "https://skinmteam.github.io/skin.nova/skin.nova.netflix/repository.nova/"

if SITE.exists():
    shutil.rmtree(SITE)
SITE.mkdir(parents=True)
WORK.mkdir(parents=True)

for asset in (ROOT / "icon.png", ROOT / "fanart.jpg"):
    with Image.open(asset) as image:
        image.verify()

skin_manifest = ET.parse(ROOT / "addon.xml").getroot()
if skin_manifest.attrib.get("id") != ADDON_ID:
    raise SystemExit(f"Unexpected skin ID: {skin_manifest.attrib.get('id')}")
skin_extension = skin_manifest.find("extension[@point='xbmc.gui.skin']")
if skin_extension is None or "default" in skin_extension.attrib:
    raise SystemExit("Invalid Kodi skin extension metadata")
if skin_extension.attrib.get("defaultresolution") != "1080i":
    raise SystemExit("Skin must target the existing 1080i resolution folder")
gui_import = skin_manifest.find("requires/import[@addon='xbmc.gui']")
if gui_import is None or gui_import.attrib.get("version") != "5.14.0":
    raise SystemExit("NOVA release must keep the validated Kodi Leia+ xbmc.gui ABI")
if not (ROOT / "language/resource.language.en_gb/strings.po").is_file():
    raise SystemExit("Required default en_GB language is missing")
with Image.open(ROOT / "icon.png") as icon:
    if icon.size not in ((256, 256), (512, 512)):
        raise SystemExit(f"Icon size not accepted by Kodi: {icon.size}")

skin_version = skin_manifest.attrib["version"]
if skin_version != "0.3.0":
    raise SystemExit(f"Unexpected skin release version: {skin_version}")

font_xml = ET.parse(ROOT / "1080i/Font.xml").getroot()
font_files = {entry.text.strip() for entry in font_xml.findall(".//filename") if entry.text}
for font_file in font_files:
    if font_file.lower() == "arial.ttf":
        continue
    if not (ROOT / "fonts" / font_file).is_file():
        raise SystemExit(f"Font declared in Font.xml is missing: {font_file}")
if len(font_xml.findall("fontset")) < 2:
    raise SystemExit("At least two selectable fontsets are required")

for path in sorted(ROOT.glob("colors/*.xml")):
    ET.parse(path)
    if path.name != "defaults.xml":
        names = {node.attrib.get("name") for node in ET.parse(path).getroot().findall("color")}
        required = {"NovaRed", "NovaFocus", "NovaWhite", "NovaMuted", "NovaBackground", "NovaPanel", "NovaShadow"}
        if not required.issubset(names):
            raise SystemExit(f"Incomplete color theme: {path.name}")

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
                archive.write(file, (PurePosixPath(addon_id) / PurePosixPath(relative.as_posix())).as_posix())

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
            raise SystemExit(f"{package.name}: wrong ZIP root: {roots}")
        manifest_path = f"{addon_id}/addon.xml"
        if manifest_path not in files:
            raise SystemExit(f"{package.name}: missing {manifest_path}")
        manifest = ET.fromstring(archive.read(manifest_path))
        if manifest.attrib.get("id") != addon_id or manifest.attrib.get("version") != version:
            raise SystemExit(f"{package.name}: add-on ID/version mismatch")
        for name in files:
            if name.lower().endswith(".xml"):
                ET.fromstring(archive.read(name))
        if addon_id == ADDON_ID:
            if f"{addon_id}/fonts/Roboto-Thin.ttf" not in files:
                raise SystemExit("Skin ZIP is missing the selectable Roboto font")
            if f"{addon_id}/1080i/Home.xml" not in files:
                raise SystemExit("Skin ZIP is missing the new Home window")
            if f"{addon_id}/colors/blue.xml" not in files:
                raise SystemExit("Skin ZIP is missing its color themes")
    checksum = Path(str(package) + ".md5")
    if not checksum.is_file() or checksum.read_text(encoding="ascii").strip() != md5(package):
        raise SystemExit(f"{package.name}: missing or invalid MD5")
    print(f"ZIP and MD5 OK: {package.name}")

# The skin archive is generated in a temporary folder and copied under the
# repository datadir. It is not a second public download in the site root.
skin_zip_name = f"{ADDON_ID}-{skin_version}.zip"
skin_zip = WORK / skin_zip_name
with zipfile.ZipFile(skin_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
    for file in sorted(ROOT.rglob("*")):
        if not file.is_file():
            continue
        relative = file.relative_to(ROOT)
        if relative.parts[0] == "tools" or file.name == "README.md":
            continue
        archive.write(file, (PurePosixPath(ADDON_ID) / PurePosixPath(relative.as_posix())).as_posix())
write_md5(skin_zip)
verify_addon_zip(skin_zip, ADDON_ID, skin_version)

repository_data = SITE / ADDON_ID / REPOSITORY_ID
skin_data = repository_data / ADDON_ID
skin_data.mkdir(parents=True, exist_ok=True)
shutil.copy2(skin_zip, skin_data / skin_zip.name)
shutil.copy2(Path(str(skin_zip) + ".md5"), Path(str(skin_data / skin_zip.name) + ".md5"))
for name in ("icon.png", "fanart.jpg"):
    shutil.copy2(ROOT / name, skin_data / name)
changelog = ROOT / "changelog.txt"
if changelog.exists():
    shutil.copy2(changelog, skin_data / f"changelog-{skin_version}.txt")

repository_manifest_text = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<addon id="{REPOSITORY_ID}" name="Nova Repository" version="{REPOSITORY_VERSION}" provider-name="skinmteam">
  <requires><import addon="xbmc.addon" version="12.0.0"/></requires>
  <extension point="xbmc.addon.repository" name="Nova Repository">
    <dir>
      <info compressed="false">{BASE_URL}addons.xml</info>
      <checksum>{BASE_URL}addons.xml.md5</checksum>
      <datadir zip="true">{BASE_URL}</datadir>
      <artdir>{BASE_URL}</artdir>
    </dir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="pt_BR">NOVA Repository</summary>
    <description lang="pt_BR">Repositório da skin NOVA para Kodi 18 Leia ou posterior.</description>
    <platform>all</platform><license>GPL-2.0-or-later</license>
    <website>https://github.com/skinmteam/skin.nova</website><source>https://github.com/skinmteam/skin.nova</source>
    <assets><icon>icon.png</icon><fanart>fanart.jpg</fanart></assets>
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
shutil.copy2(Path(str(repository_zip) + ".md5"), Path(str(repository_zip_in_datadir) + ".md5"))

repository_manifest = ET.parse(repository_folder / "addon.xml").getroot()
skin_manifest = ET.parse(ROOT / "addon.xml").getroot()
addons = ET.Element("addons")
addons.append(repository_manifest)
addons.append(skin_manifest)
ET.indent(addons, space="  ")
addons_path = repository_data / "addons.xml"
addons_bytes = ET.tostring(addons, encoding="UTF-8", xml_declaration=True)
addons_path.write_bytes(addons_bytes)
(repository_data / "addons.xml.md5").write_text(hashlib.md5(addons_bytes).hexdigest(), encoding="ascii")
for name in ("icon.png", "fanart.jpg"):
    shutil.copy2(ROOT / name, repository_data / name)

index_html = f"""<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">
<html><head><title>Index of /</title></head>
<body><h1>NOVA Kodi Repository</h1><ul>
<li><a href="{repository_zip_name}">{repository_zip_name}</a></li>
</ul></body></html>"""
(SITE / "index.html").write_text(index_html, encoding="utf-8")

kodi_anchor = re.compile(r'<a href="([^"]*)"[^>]*>\s*(.*?)\s*</a>(.+?)(?=<a|</tr|$)', re.IGNORECASE | re.DOTALL)
matches = kodi_anchor.findall(index_html)
visible_files = []
for href, label, _metadata in matches:
    href, label = href.strip(), re.sub(r"\s+", " ", label).strip()
    if href != label:
        raise SystemExit(f"Kodi ignores link: {href!r} != {label!r}")
    target = SITE / href
    if not target.is_file() or target.suffix.lower() != ".zip":
        raise SystemExit(f"Repository link does not point to a real ZIP: {href}")
    visible_files.append(href)
if visible_files != [repository_zip_name]:
    raise SystemExit(f"Root must expose only the repository ZIP, got {visible_files}")
if {path.name for path in SITE.glob("*.zip")} != {repository_zip_name}:
    raise SystemExit("A direct skin ZIP or unexpected package is exposed at site root")

feed_root = ET.parse(addons_path).getroot()
feed_versions = {a.attrib.get("id"): a.attrib.get("version") for a in feed_root.findall("addon")}
if feed_versions.get(REPOSITORY_ID) != REPOSITORY_VERSION or feed_versions.get(ADDON_ID) != skin_version:
    raise SystemExit("Repository feed version mismatch")
if hashlib.md5(addons_path.read_bytes()).hexdigest() != (repository_data / "addons.xml.md5").read_text(encoding="ascii").strip():
    raise SystemExit("addons.xml MD5 mismatch")

verify_addon_zip(skin_data / skin_zip_name, ADDON_ID, skin_version)
verify_addon_zip(repository_folder / repository_zip_name, REPOSITORY_ID, REPOSITORY_VERSION)

for xml_file in list(ROOT.glob("1080i/*.xml")) + list(ROOT.glob("colors/*.xml")) + [ROOT / "addon.xml"]:
    ET.parse(xml_file)
home = (ROOT / "1080i/Home.xml").read_text(encoding="utf-8")
for required in (
    "Container(9020).ListItem.Art(fanart)",
    "Container(9020).ListItem.Plot",
    "ListItem.Art(poster)",
    "<content>recentlyplayedmovies</content>",
    '<content sortby="rating" sortorder="descending" limit="16">movies</content>',
):
    if required not in home:
        raise SystemExit(f"Home missing native Kodi library binding: {required}")

shutil.rmtree(WORK)
print("Kodi HTTP directory OK: only the bootstrap repository ZIP is public at site root.")
print(f"Repository ZIP: {repository_zip}")
print(f"Skin ZIP inside repository: {skin_data / skin_zip_name}")
print(f"Kodi feed: {addons_path}; skin {skin_version}; repository {REPOSITORY_VERSION}")
