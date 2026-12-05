from pathlib import Path
import zipfile, hashlib, shutil, xml.etree.ElementTree as ET
from PIL import Image

root = Path(__file__).resolve().parents[1]
site = Path("site")
repo = site / "skin.nova.netflix" / "repository.nova"
repo.mkdir(parents=True, exist_ok=True)
# Fail the build if the image assets are malformed before publishing.
for asset in (root / "icon.png", root / "fanart.jpg"):
    with Image.open(asset) as image:
        image.verify()

version = ET.parse(root / "addon.xml").getroot().attrib["version"]
skin_zip = site / "downloads" / f"skin.nova.netflix-{version}.zip"
skin_zip.parent.mkdir(parents=True, exist_ok=True)

# Kodi skin package: ZIP root contains the skin.nova.netflix addon folder.
with zipfile.ZipFile(skin_zip, "w", zipfile.ZIP_DEFLATED) as archive:
    for file in root.rglob("*"):
        if file.is_file() and file.name != "README.md":
            archive.write(file, file.relative_to(root.parent))

# Kodi's repository datadir expects: datadir/addon.id/addon.id-version.zip
skin_data = repo / "skin.nova.netflix"
skin_data.mkdir(parents=True, exist_ok=True)
shutil.copy2(skin_zip, skin_data / skin_zip.name)
shutil.copy2(root / "icon.png", skin_data / "icon.png")
shutil.copy2(root / "fanart.jpg", skin_data / "fanart.jpg")

base = "https://skinmteam.github.io/skin.nova/skin.nova.netflix/repository.nova/"

# Repository addon itself, version bumped so Kodi can replace the old broken schema.
repository_version = "1.0.1"
repository_addon = f"""<?xml version="1.0" encoding="UTF-8"?>
<addon id="repository.nova" name="Nova Repository" version="{repository_version}" provider-name="skinmteam">
  <requires><import addon="xbmc.addon" version="12.0.0"/></requires>
  <extension point="xbmc.addon.repository">
    <dir>
      <info compressed="false">{base}addons.xml</info>
      <checksum>{base}addons.xml.md5</checksum>
      <datadir zip="true">{base}</datadir>
      <artdir>{base}</artdir>
      <hashes>false</hashes>
    </dir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="pt_BR">Repositório Nova para Kodi</summary>
    <description lang="pt_BR">Distribui a skin Nova para Kodi.</description>
    <platform>all</platform>
    <license>GPL-2.0-or-later</license>
    <assets><icon>icon.png</icon><fanart>fanart.jpg</fanart></assets>
  </extension>
</addon>
"""
repository_folder = repo / "repository.nova"
repository_folder.mkdir(exist_ok=True)
(repository_folder / "addon.xml").write_text(repository_addon, encoding="utf-8")
shutil.copy2(root / "icon.png", repository_folder / "icon.png")
shutil.copy2(root / "fanart.jpg", repository_folder / "fanart.jpg")

repository_zip = repo / f"repository.nova-{repository_version}.zip"
with zipfile.ZipFile(repository_zip, "w", zipfile.ZIP_DEFLATED) as archive:
    for file in repository_folder.iterdir():
        if file.is_file():
            archive.write(file, Path("repository.nova") / file.name)

# Feed entry mirrors the addon's own addon.xml and advertises both assets.
skin_addon = ET.parse(root / "addon.xml").getroot()
skin_addon.find("extension[@point='xbmc.addon.metadata']/assets")
addons = ET.Element("addons")
addons.append(skin_addon)
addons_path = repo / "addons.xml"
ET.ElementTree(addons).write(addons_path, encoding="utf-8", xml_declaration=True)
(repo / "addons.xml.md5").write_text(
    hashlib.md5(addons_path.read_bytes()).hexdigest(), encoding="ascii"
)
(repo / "index.html").write_text(
    '<h1>Nova Kodi Repository</h1>'
    f'<a href="repository.nova-{repository_version}.zip">repository.nova-{repository_version}.zip</a>',
    encoding="utf-8"
)

# Verify the repository manifest schema and both installable ZIPs before publishing.
repository_tree = ET.parse(repository_folder / "addon.xml").getroot()
repository_dir = repository_tree.find("extension[@point='xbmc.addon.repository']/dir")
assert repository_dir is not None, "Kodi repository XML must contain an <dir> block"
assert repository_dir.findtext("info") == base + "addons.xml"
assert repository_dir.findtext("checksum") == base + "addons.xml.md5"
assert repository_dir.findtext("datadir") == base
assert hashlib.md5(addons_path.read_bytes()).hexdigest() == (repo / "addons.xml.md5").read_text()
for package in (repository_zip, skin_data / skin_zip.name):
    with zipfile.ZipFile(package) as archive:
        assert archive.testzip() is None, f"Corrupt ZIP: {package}"
        assert any(name.endswith("addon.xml") for name in archive.namelist()), f"Missing addon.xml: {package}"
with zipfile.ZipFile(skin_data / skin_zip.name) as archive:
    assert "skin.nova.netflix/icon.png" in archive.namelist(), "Skin ZIP is missing its icon"
with zipfile.ZipFile(repository_zip) as archive:
    assert "repository.nova/icon.png" in archive.namelist(), "Repository ZIP is missing its icon"

# Preserve the requested minimal root page: title and only two ZIP files.
(site / "index.html").write_text(
    '<h1>Nova Kodi Repository</h1>'
    f'<a href="skin.nova.netflix/repository.nova/repository.nova-{repository_version}.zip">repository.nova-{repository_version}.zip</a><br>'
    f'<a href="downloads/skin.nova.netflix-{version}.zip">skin.nova.netflix-{version}.zip</a>',
    encoding="utf-8"
)
