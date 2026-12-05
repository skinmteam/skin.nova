from pathlib import Path
import zipfile, hashlib, shutil, xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
site = Path("site")
repo = site / "skin.nova.netflix" / "repository.nova"
repo.mkdir(parents=True, exist_ok=True)
version = ET.parse(root / "addon.xml").getroot().attrib["version"]
skin_zip = site / "downloads" / f"skin.nova.netflix-{version}.zip"
skin_zip.parent.mkdir(parents=True, exist_ok=True)

# Archive with the Kodi addon folder at the ZIP root.
with zipfile.ZipFile(skin_zip, "w", zipfile.ZIP_DEFLATED) as archive:
    for file in root.rglob("*"):
        if file.is_file() and file.name != "README.md":
            archive.write(file, file.relative_to(root.parent))
shutil.copy2(skin_zip, repo / skin_zip.name)

base = "https://skinmteam.github.io/skin.nova/skin.nova.netflix/repository.nova/"
repo_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<addon id="repository.nova" name="Nova Repository" version="1.0.0" provider-name="skinmteam">
  <extension point="xbmc.addon.repository">
    <info>{base}addons.xml</info>
    <checksum>{base}addons.xml.md5</checksum>
    <datadir zip="true">{base}</datadir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary>Nova Kodi Repository</summary><description>Nova Skin repository</description>
    <platform>all</platform><license>GPL-2.0-or-later</license>
  </extension>
</addon>
"""
folder = repo / "repository.nova"
folder.mkdir(exist_ok=True)
(folder / "addon.xml").write_text(repo_xml, encoding="utf-8")
with zipfile.ZipFile(repo / "repository.nova-1.0.0.zip", "w", zipfile.ZIP_DEFLATED) as archive:
    archive.write(folder / "addon.xml", "repository.nova/addon.xml")

addons = f"""<?xml version="1.0" encoding="UTF-8"?>
<addons><addon id="skin.nova.netflix" name="Nova Netflix-style" version="{version}" provider-name="skinmteam">
<requires><import addon="xbmc.gui" version="5.15.0"/></requires>
<extension point="xbmc.gui.skin" defaultresolution="1080i" default="Home.xml"/>
<extension point="xbmc.addon.metadata"><summary>Nova Kodi Skin</summary>
<description>Original Portuguese streaming interface</description><platform>all</platform>
<license>GPL-2.0-or-later</license></extension>
<source>{base}skin.nova.netflix-{version}.zip</source></addon></addons>
"""
(repo / "addons.xml").write_text(addons, encoding="utf-8")
(repo / "addons.xml.md5").write_text(hashlib.md5((repo / "addons.xml").read_bytes()).hexdigest(), encoding="ascii")
(repo / "index.html").write_text(
    '<h1>Nova Kodi Repository</h1><a href="repository.nova-1.0.0.zip">Kodi Repository ZIP</a>',
    encoding="utf-8"
)

(site / "skin.nova.netflix").mkdir(exist_ok=True)
for filename in ("icon.png", "fanart.jpg"):
    shutil.copy2(root / filename, site / "skin.nova.netflix" / filename)

# Match the simple Kodi repository directory page: heading and archive filenames only.
(site / "index.html").write_text(
    '<h1>Nova Kodi Repository</h1>'
    '<a href="skin.nova.netflix/repository.nova/repository.nova-1.0.0.zip">repository.nova-1.0.0.zip</a><br>'
    f'<a href="downloads/skin.nova.netflix-{version}.zip">skin.nova.netflix-{version}.zip</a>',
    encoding="utf-8"
)
