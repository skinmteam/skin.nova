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
SKIN_VERSION_EXPECTED = "0.4.4"
REPOSITORY_VERSION = "1.0.9"
BASE_URL = "https://skinmteam.github.io/skin.nova/"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_md5(path: Path) -> Path:
    checksum = Path(str(path) + ".md5")
    checksum.write_text(md5(path), encoding="ascii")
    return checksum


def write_sha256(path: Path) -> Path:
    checksum = Path(str(path) + ".sha256")
    checksum.write_text(sha256(path), encoding="ascii")
    return checksum


def zip_addon_folder(source_folder: Path, destination: Path, addon_id: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
        for file in sorted(source_folder.rglob("*")):
            if not file.is_file():
                continue
            relative = file.relative_to(source_folder)
            archive.write(
                file,
                (PurePosixPath(addon_id) / PurePosixPath(relative.as_posix())).as_posix(),
            )


def verify_addon_zip(package: Path, addon_id: str, version: str) -> None:
    require(package.is_file(), f"Missing ZIP: {package}")
    with zipfile.ZipFile(package) as archive:
        corrupt_member = archive.testzip()
        require(corrupt_member is None, f"Corrupt ZIP member: {corrupt_member}")
        files = [name for name in archive.namelist() if not name.endswith("/")]
        roots = {PurePosixPath(name).parts[0] for name in files}
        require(roots == {addon_id}, f"{package.name}: expected only {addon_id}/, got {roots}")
        manifest_path = f"{addon_id}/addon.xml"
        require(manifest_path in files, f"{package.name}: missing {manifest_path}")
        manifest = ET.fromstring(archive.read(manifest_path))
        require(manifest.attrib.get("id") == addon_id, f"{package.name}: wrong add-on ID")
        require(manifest.attrib.get("version") == version, f"{package.name}: wrong version")
        for name in files:
            if name.lower().endswith(".xml"):
                ET.fromstring(archive.read(name))
        if addon_id == ADDON_ID:
            required_files = (
                f"{addon_id}/1080i/Home.xml",
                f"{addon_id}/1080i/custom11100.xml",
                f"{addon_id}/1080i/custom11101.xml",
                f"{addon_id}/1080i/MyVideoNav.xml",
                f"{addon_id}/1080i/MyMusicNav.xml",
                f"{addon_id}/1080i/Font.xml",
                f"{addon_id}/LICENSE.txt",
                f"{addon_id}/fonts/Roboto-Thin.ttf",
                f"{addon_id}/media/profile.png",
                f"{addon_id}/media/chip.png",
                f"{addon_id}/colors/blue.xml",
                f"{addon_id}/colors/red.xml",
                f"{addon_id}/colors/violet.xml",
                f"{addon_id}/colors/green.xml",
                f"{addon_id}/colors/gold.xml",
            )
            for required in required_files:
                require(required in files, f"{package.name}: missing {required}")
    checksum = Path(str(package) + ".md5")
    require(checksum.is_file(), f"{package.name}: missing MD5")
    require(checksum.read_text(encoding="ascii").strip() == md5(package),
            f"{package.name}: MD5 mismatch")
    sha_checksum = Path(str(package) + ".sha256")
    require(sha_checksum.is_file(), f"{package.name}: missing SHA-256 sidecar")
    require(sha_checksum.read_text(encoding="ascii").strip() == sha256(package),
            f"{package.name}: SHA-256 mismatch")
    print(f"ZIP OK + MD5 + SHA-256 OK: {package.name}")


# Start with a clean website. The only ZIP in its root is the repository
# installer; the skin itself is published inside the repository datadir.
if SITE.exists():
    shutil.rmtree(SITE)
SITE.mkdir(parents=True)
WORK.mkdir(parents=True)

for artwork in (ROOT / "icon.png", ROOT / "fanart.jpg"):
    with Image.open(artwork) as image:
        image.verify()
with Image.open(ROOT / "icon.png") as icon:
    require(icon.size in ((256, 256), (512, 512)),
            f"Kodi icon must be 256x256 or 512x512, got {icon.size}")
    require(icon.mode in ("RGB", "RGBA"),
            f"Kodi icon must be RGB/RGBA PNG, got {icon.mode}")
    if icon.mode == "RGBA":
        require(icon.getchannel("A").getextrema() == (255, 255),
                "Kodi add-on icon must have a fully opaque background")
with Image.open(ROOT / "fanart.jpg") as fanart:
    require(fanart.format == "JPEG"
            and fanart.size in ((1280, 720), (1920, 1080), (3840, 2160)),
            f"Kodi fanart must be a supported 16:9 JPEG, got {fanart.format} {fanart.size}")
require((ROOT / "LICENSE.txt").is_file(),
        "Kodi skin package must include the full LICENSE.txt")

skin_manifest = ET.parse(ROOT / "addon.xml").getroot()
require(skin_manifest.attrib.get("id") == ADDON_ID, "Unexpected skin add-on ID")
skin_version = skin_manifest.attrib["version"]
require(skin_version == SKIN_VERSION_EXPECTED,
        f"Expected skin version {SKIN_VERSION_EXPECTED}, got {skin_version}")
skin_extension = skin_manifest.find("extension[@point='xbmc.gui.skin']")
require(skin_extension is not None, "Skin is missing xbmc.gui.skin extension")
require("defaultresolution" not in skin_extension.attrib,
        "Use the Kodi res folder entry instead of deprecated defaultresolution")
require("default" not in skin_extension.attrib,
        "Remove invalid default attribute from xbmc.gui.skin")
skin_resolutions = skin_extension.findall("res")
require(len(skin_resolutions) == 1,
        "Skin must declare exactly one Kodi resolution in xbmc.gui.skin")
default_res = skin_resolutions[0]
require(
    default_res.attrib.get("width") == "1920"
    and default_res.attrib.get("height") == "1080"
    and default_res.attrib.get("aspect") == "1.78"
    and default_res.attrib.get("default") == "true"
    and default_res.attrib.get("folder") == "1080i",
    "Skin must declare 1920x1080 16:9 default resolution in the 1080i folder",
)
metadata_extension = skin_manifest.find("extension[@point='xbmc.addon.metadata']")
require(metadata_extension is not None, "Skin metadata extension is missing")
require(metadata_extension.find("summary[@lang='en_GB']") is not None,
        "Skin must include an en_GB summary")
require(metadata_extension.find("description[@lang='en_GB']") is not None,
        "Skin must include an en_GB description")
gui_import = skin_manifest.find("requires/import[@addon='xbmc.gui']")
require(gui_import is not None and gui_import.attrib.get("version") == "5.12.0",
        "NOVA must declare the validated Kodi Krypton+ xbmc.gui ABI")
require((ROOT / "language/resource.language.en_gb/strings.po").is_file(),
        "Required en_GB language strings are missing")
require((ROOT / "language/resource.language.pt_br/strings.po").is_file(),
        "Required pt_BR language strings are missing")

# Every visible static label must use Kodi's localization system and exist
# in both shipped language catalogs.
localized_ids = set()
for xml_file in (ROOT / "1080i").glob("*.xml"):
    xml_text = xml_file.read_text(encoding="utf-8")
    localized_ids.update(re.findall(r"\$LOCALIZE\[([0-9]+)\]", xml_text))
    xml_root = ET.parse(xml_file).getroot()
    for label in xml_root.findall(".//label"):
        value = (label.text or "").strip()
        require(not value or "$" in value or value.startswith("!"),
                f"Unlocalized hard-coded label in {xml_file.name}: {value}")
for language_path in (
    ROOT / "language/resource.language.en_gb/strings.po",
    ROOT / "language/resource.language.pt_br/strings.po",
):
    po_text = language_path.read_text(encoding="utf-8")
    available_ids = set(re.findall(r'msgctxt "#([0-9]+)"', po_text))
    require(localized_ids <= available_ids,
            f"{language_path.parent.name} is missing localized IDs: {sorted(localized_ids - available_ids)}")
    require(len(available_ids) == len(re.findall(r'msgctxt "#([0-9]+)"', po_text)),
            f"Duplicate localization IDs in {language_path.parent.name}")

# Check the font registry and that every bundled font exists.
font_xml_path = ROOT / "1080i/Font.xml"
font_root = ET.parse(font_xml_path).getroot()
fontsets = font_root.findall("fontset")
require(len(fontsets) >= 3, "NOVA must provide at least three font choices")
for entry in font_root.findall(".//filename"):
    filename = (entry.text or "").strip()
    if filename.lower() == "arial.ttf":
        continue
    require((ROOT / "fonts" / filename).is_file(),
            f"Font declared in Font.xml is missing: {filename}")
for fontset in fontsets:
    names = {font.findtext("name") for font in fontset.findall("font")}
    require({"font13", "NovaSmall", "NovaMenu", "NovaInfo", "NovaTitle", "NovaHero", "NovaRank"} <= names,
            f"Incomplete fontset or missing mandatory font13: {fontset.attrib.get('id')}")

# Validate all available Kodi colour theme XML files.
required_colors = {
    "NovaRed", "NovaFocus", "NovaWhite", "NovaMuted",
    "NovaBackground", "NovaPanel", "NovaRank", "NovaShadow",
}
color_files = sorted((ROOT / "colors").glob("*.xml"))
for color_file in color_files:
    color_root = ET.parse(color_file).getroot()
    if color_file.name != "defaults.xml":
        names = {node.attrib.get("name") for node in color_root.findall("color")}
        require(required_colors <= names, f"Incomplete color theme: {color_file.name}")
require({"red.xml", "blue.xml", "violet.xml", "green.xml", "gold.xml"} <=
        {path.name for path in color_files}, "One or more selectable colour themes are missing")

# Parse every skin window/manifest before packaging.
xml_files = (
    list((ROOT / "1080i").glob("*.xml"))
    + list((ROOT / "colors").glob("*.xml"))
    + [ROOT / "addon.xml"]
)
for xml_file in xml_files:
    ET.parse(xml_file)
    print("XML OK:", xml_file.relative_to(ROOT))

home = (ROOT / "1080i/Home.xml").read_text(encoding="utf-8")
for required in (
    "NovaTopBar",
    "Container(9400).ListItem.Art(fanart)",
    "Container(9400).ListItem.Art(clearlogo)",
    "Container(9400).ListItem.PlotOutline",
    "Container(9400).ListItem.Premiered",
    "Container(9400).ListItem.Rating",
    "videodb://movies/titles/",
    "ListItem.CurrentItem",
    "NovaCategory6Name",
):
    require(required in home, f"Home is missing expected feature: {required}")

category_window = (ROOT / "1080i/custom11100.xml").read_text(encoding="utf-8")
for required in ("<window id=\"11100\">", "Skin.SetString(NovaCategory1Name)", "Skin.SetPath(NovaCategory1Path)",
                 "Skin.Reset(NovaCategory6Name)", "Skin.Reset(NovaCategory6Path)"):
    require(required in category_window, f"Custom category manager is missing: {required}")
includes_window = (ROOT / "1080i/Includes.xml").read_text(encoding="utf-8")
require('<control type="button" id="9005">' in includes_window
        and "ActivateWindow(profiles)" in includes_window,
        "NOVA top bar must provide a working profile navigation target")
includes_root = ET.fromstring(includes_window)
header_control_ids = {node.attrib.get("id") for node in includes_root.findall(".//control")}
require({"9000", "9001", "9002", "9003", "9004", "9005"} <= header_control_ids,
        "NOVA header is missing one or more focusable navigation controls")
category_root = ET.fromstring(category_window)
category_default = category_root.findtext("defaultcontrol")
category_control_ids = {node.attrib.get("id") for node in category_root.findall(".//control")}
require(category_default in category_control_ids,
        f"Category manager default focus {category_default!r} does not exist")
settings_window = (ROOT / "1080i/custom11101.xml").read_text(encoding="utf-8")
require('<window id="11101">' in settings_window,
        "NOVA appearance window must be custom11101.xml with window ID 11101")
settings_root = ET.fromstring(settings_window)
settings_default = settings_root.findtext("defaultcontrol")
settings_control_ids = {node.attrib.get("id") for node in settings_root.findall(".//control")}
require(settings_default in settings_control_ids,
        f"Appearance window default focus {settings_default!r} does not exist")
video_window = (ROOT / "1080i/MyVideoNav.xml").read_text(encoding="utf-8")
require('<window id="videos">' in video_window and "<content" in video_window,
        "Kodi videos navigation window is missing its standard definition")
music_window = (ROOT / "1080i/MyMusicNav.xml").read_text(encoding="utf-8")
require('<window id="music">' in music_window and "<content" in music_window,
        "Kodi music navigation window is missing its standard definition")
for obsolete_window in (
    "CustomCategories.xml", "NovaSettings.xml", "Movies.xml", "TVShows.xml",
    "Music.xml", "custom1100.xml", "custom1101.xml",
):
    require(not (ROOT / "1080i" / obsolete_window).exists(),
            f"Obsolete, non-standard window file remains: {obsolete_window}")
for custom_window in sorted((ROOT / "1080i").glob("custom*.xml")):
    match = re.fullmatch(r"custom(\d{5})\.xml", custom_window.name)
    require(match is not None,
            f"Custom Kodi window must use customNNNN.xml naming: {custom_window.name}")
    window_id = int(match.group(1))
    require(11100 <= window_id <= 11199,
            f"Custom Kodi window ID must be in reserved 11100–11199 range: {window_id}")
    custom_root = ET.parse(custom_window).getroot()
    require(custom_root.attrib.get("id") == str(window_id),
            f"Custom window filename and XML id do not match: {custom_window.name}")

# Build the skin's real installable ZIP in a private work folder.
skin_zip_name = f"{ADDON_ID}-{skin_version}.zip"
skin_zip = WORK / skin_zip_name
with zipfile.ZipFile(skin_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
    for file in sorted(ROOT.rglob("*")):
        if not file.is_file():
            continue
        relative = file.relative_to(ROOT)
        if relative.parts[0] == "tools" or file.name == "README.md":
            continue
        archive.write(
            file,
            (PurePosixPath(ADDON_ID) / PurePosixPath(relative.as_posix())).as_posix(),
        )
write_md5(skin_zip)
write_sha256(skin_zip)
verify_addon_zip(skin_zip, ADDON_ID, skin_version)

# Place the skin ZIP in the standard Kodi repository datadir structure:
# datadir/skin.nova.netflix/skin.nova.netflix-version.zip
repository_data = SITE  # Kodi repository HTTP root
skin_data = repository_data / ADDON_ID
skin_data.mkdir(parents=True, exist_ok=True)
shutil.copy2(skin_zip, skin_data / skin_zip.name)
shutil.copy2(Path(str(skin_zip) + ".md5"), Path(str(skin_data / skin_zip.name) + ".md5"))
shutil.copy2(Path(str(skin_zip) + ".sha256"), Path(str(skin_data / skin_zip.name) + ".sha256"))
for name in ("icon.png", "fanart.jpg"):
    shutil.copy2(ROOT / name, skin_data / name)
changelog = ROOT / "changelog.txt"
if changelog.is_file():
    shutil.copy2(changelog, skin_data / f"changelog-{skin_version}.txt")

# Build the repository add-on that users install first.
repository_manifest_text = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<addon id="{REPOSITORY_ID}" name="NOVA Repository" version="{REPOSITORY_VERSION}" provider-name="skinmteam">
  <requires><import addon="xbmc.addon" version="12.0.0"/></requires>
  <extension point="xbmc.addon.repository" name="NOVA Repository">
    <dir>
      <info compressed="false">{BASE_URL}addons.xml</info>
      <checksum>{BASE_URL}addons.xml.md5</checksum>
      <datadir>{BASE_URL}</datadir>
      <hashes>sha256</hashes>
    </dir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="en_GB">NOVA Repository for the NOVA Netflix-style Kodi skin</summary>
    <description lang="en_GB">Repository providing the NOVA Netflix-style skin and its updates for Kodi.</description>
    <summary lang="pt_BR">NOVA Repository</summary>
    <description lang="pt_BR">Repositório da skin NOVA Netflix-style para Kodi 17 Krypton ou posterior.</description>
    <platform>all</platform>
    <license>GPL-2.0-or-later</license>
    <website>https://github.com/skinmteam/skin.nova</website>
    <source>https://github.com/skinmteam/skin.nova</source>
    <assets><icon>icon.png</icon><fanart>fanart.jpg</fanart></assets>
  </extension>
</addon>
"""
repository_folder = repository_data / REPOSITORY_ID
repository_folder.mkdir(parents=True, exist_ok=True)
repository_manifest_path = repository_folder / "addon.xml"
repository_manifest_path.write_text(repository_manifest_text, encoding="utf-8")
repository_manifest_check = ET.parse(repository_manifest_path).getroot()
repository_metadata_check = repository_manifest_check.find("extension[@point='xbmc.addon.metadata']")
require(repository_metadata_check is not None, "Repository metadata extension is missing")
require(repository_metadata_check.find("summary[@lang='en_GB']") is not None,
        "Repository must include an en_GB summary")
require(repository_metadata_check.find("description[@lang='en_GB']") is not None,
        "Repository must include an en_GB description")
repository_dir = repository_manifest_check.find("extension[@point='xbmc.addon.repository']/dir")
require(repository_dir is not None, "Repository directory definition is missing")
require(repository_dir.findtext("info") == f"{BASE_URL}addons.xml",
        "Repository info URL does not point to the generated master feed")
require(repository_dir.findtext("checksum") == f"{BASE_URL}addons.xml.md5",
        "Repository checksum URL does not point to the generated checksum")
require(repository_dir.findtext("datadir") == BASE_URL,
        "Repository datadir must point to the HTTP root containing add-on ID folders")
require(repository_dir.find("datadir").attrib.get("zip") == "true",
        "Repository must declare ZIP package delivery for current Kodi-compatible SHA-256 package verification")
require(repository_dir.findtext("hashes") == "sha256",
        "Repository must use supported SHA-256 package hashes with static sidecars")
for name in ("icon.png", "fanart.jpg"):
    shutil.copy2(ROOT / name, repository_folder / name)

repository_zip_name = f"{REPOSITORY_ID}-{REPOSITORY_VERSION}.zip"
repository_zip = SITE / repository_zip_name
zip_addon_folder(repository_folder, repository_zip, REPOSITORY_ID)
write_md5(repository_zip)
write_sha256(repository_zip)
verify_addon_zip(repository_zip, REPOSITORY_ID, REPOSITORY_VERSION)

repository_zip_in_datadir = repository_folder / repository_zip_name
shutil.copy2(repository_zip, repository_zip_in_datadir)
shutil.copy2(Path(str(repository_zip) + ".md5"), Path(str(repository_zip_in_datadir) + ".md5"))
shutil.copy2(Path(str(repository_zip) + ".sha256"), Path(str(repository_zip_in_datadir) + ".sha256"))

# The bootstrap repository ZIP is installed separately. The remote
# catalog contains only the actual skin add-on, avoiding a self-entry in
# Kodi's category browser.
skin_manifest = ET.parse(ROOT / "addon.xml").getroot()
addons = ET.Element("addons")
addons.append(skin_manifest)
ET.indent(addons, space="  ")
addons_path = repository_data / "addons.xml"
addons_bytes = ET.tostring(addons, encoding="UTF-8", xml_declaration=True)
addons_path.write_bytes(addons_bytes)
(repository_data / "addons.xml.md5").write_text(
    hashlib.md5(addons_bytes).hexdigest(), encoding="ascii"
)

# HTTPDirectory in Kodi requires link text == href. Publish only the
# repository bootstrap ZIP in the public root; the skin remains in datadir.
index_html = f"""<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">
<html>
<head><title>Index of /</title></head>
<body>
<h1>NOVA Kodi Repository</h1>
<ul><li><a href="{repository_zip_name}">{repository_zip_name}</a></li></ul>
</body>
</html>
"""
(SITE / "index.html").write_text(index_html, encoding="utf-8")

anchor_pattern = re.compile(
    r'<a href="([^"]*)"[^>]*>\s*(.*?)\s*</a>(.+?)(?=<a|</tr|$)',
    re.IGNORECASE | re.DOTALL,
)
visible_files = []
for href, label, _metadata in anchor_pattern.findall(index_html):
    href = href.strip()
    label = re.sub(r"\s+", " ", label).strip()
    require(href == label, f"Kodi would ignore link: {href!r} != {label!r}")
    target = SITE / href
    require(target.is_file() and target.suffix.lower() == ".zip",
            f"Repository link is not a real ZIP: {href}")
    visible_files.append(href)

require(visible_files == [repository_zip_name],
        f"Public root must expose only {repository_zip_name}; found {visible_files}")
require({path.name for path in SITE.glob("*.zip")} == {repository_zip_name},
        "An extra ZIP is present in the public root")
require((SITE / "addons.xml").is_file()
        and (SITE / "addons.xml.md5").is_file(),
        "The master catalog and its checksum must be published at the HTTP root")
require((SITE / ADDON_ID / skin_zip.name).is_file(),
        "The skin ZIP must be located in /skin.nova.netflix/ at the HTTP root")
require((SITE / REPOSITORY_ID / "icon.png").is_file()
        and (SITE / REPOSITORY_ID / "fanart.jpg").is_file(),
        "Repository add-on art must be served from /repository.nova/")

# Validate feed, checksums, package equality and Kodi datadir paths.
feed_root = ET.parse(addons_path).getroot()
feed_versions = {node.attrib.get("id"): node.attrib.get("version")
                 for node in feed_root.findall("addon")}
require(feed_versions == {ADDON_ID: skin_version},
        f"Repository catalog must contain only the installable skin, got {feed_versions}")
for feed_addon in feed_root.findall("addon"):
    feed_metadata = feed_addon.find("extension[@point='xbmc.addon.metadata']")
    require(feed_metadata is not None,
            f"Feed add-on {feed_addon.attrib.get('id')} has no metadata extension")
    require(feed_metadata.find("summary[@lang='en_GB']") is not None,
            f"Feed add-on {feed_addon.attrib.get('id')} lacks an en_GB summary")
    require(feed_metadata.find("description[@lang='en_GB']") is not None,
            f"Feed add-on {feed_addon.attrib.get('id')} lacks an en_GB description")
skin_feed_addon = next((node for node in feed_root.findall("addon")
                        if node.attrib.get("id") == ADDON_ID), None)
require(skin_feed_addon is not None, "NOVA skin is not indexed in addons.xml")
skin_feed_extension = skin_feed_addon.find("extension[@point='xbmc.gui.skin']")
require(skin_feed_extension is not None,
        "NOVA skin is not classified as a xbmc.gui.skin add-on in addons.xml")
skin_feed_res = skin_feed_extension.find("res")
require(skin_feed_res is not None
        and skin_feed_res.attrib.get("folder") == "1080i"
        and skin_feed_res.attrib.get("default") == "true",
        "NOVA skin resolution is not present in the published master feed")
feed_md5_path = repository_data / "addons.xml.md5"
require(feed_md5_path.read_text(encoding="ascii").strip() == md5(addons_path),
        "addons.xml MD5 mismatch")

verify_addon_zip(skin_data / skin_zip.name, ADDON_ID, skin_version)
verify_addon_zip(repository_folder / repository_zip_name, REPOSITORY_ID, REPOSITORY_VERSION)
require((skin_data / skin_zip.name).read_bytes() == skin_zip.read_bytes(),
        "Skin ZIP copied to datadir differs from generated package")
require((repository_folder / repository_zip_name).read_bytes() == repository_zip.read_bytes(),
        "Repository ZIP copied to datadir differs from bootstrap package")
require(addons_path == SITE / "addons.xml",
        "Kodi master catalog is not at the declared HTTP root")
require(feed_md5_path == SITE / "addons.xml.md5",
        "Kodi catalog checksum is not at the declared HTTP root")

shutil.rmtree(WORK)
print("Kodi site validation OK.")
print(f"Public ZIP: {repository_zip}")
print(f"Internal skin ZIP: {skin_data / skin_zip.name}")
print(f"Feed: {addons_path}")
print(f"Versions: repository {REPOSITORY_VERSION}; skin {skin_version}")
