from pathlib import Path, PurePosixPath
import hashlib
import json
import shutil
import urllib.request
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
UPSTREAM_BASE = "https://raw.githubusercontent.com/skinmteam/skin.nova.cine"
API_COMMIT = "https://api.github.com/repos/skinmteam/skin.nova.cine/commits/main"
API_TREE_BASE = "https://api.github.com/repos/skinmteam/skin.nova.cine/git/trees"
BASE = "https://skinmteam.github.io/skin.nova/"
REPO_ID = "repository.nova"
REPO_VERSION = "1.0.4"
TMDB_DEPENDENCIES = {"metadata.themoviedb.org.python": "3.3.0", "metadata.tvshows.themoviedb.org.python": "1.7.14"}


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "NOVA-Kodi-Repository-Builder"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def zip_folder(folder: Path, output: Path, addon_id: str) -> None:
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                archive.write(path, (PurePosixPath(addon_id) / path.relative_to(folder).as_posix()).as_posix())


# Replace the legacy NOVA Netflix-style site payload. Keep the public root
# deliberately simple: only the repository bootstrap ZIP is advertised.
for path in list(SITE.iterdir()):
    if path.is_file() and (".zip" in path.name or path.name in ("index.html", "addons.xml", "addons.xml.md5")):
        path.unlink()
    elif path.is_dir() and path.name in ("skin.nova.netflix", "repository.nova", "nexus", "omega", ".build"):
        shutil.rmtree(path)

# Pin every raw-file download to the exact source commit. This avoids a
# GitHub raw CDN cache returning an older addons.xml beside a newer ZIP tree.
source_commit = json.loads(fetch(API_COMMIT))["sha"]
UPSTREAM = f"{UPSTREAM_BASE}/{source_commit}"
API_TREE = f"{API_TREE_BASE}/{source_commit}?recursive=1"
tree = json.loads(fetch(API_TREE))
paths = [item["path"] for item in tree["tree"] if item.get("type") == "blob"]
catalogs = {}
addon_versions = {}
for kodi_branch in ("nexus", "omega"):
    catalog_data = fetch(f"{UPSTREAM}/{kodi_branch}/addons.xml")
    root = ET.fromstring(catalog_data)
    require_ids = set()
    for addon in root.findall("addon"):
        addon_id = addon.attrib.get("id")
        version = addon.attrib.get("version")
        if addon_id and version:
            require_ids.add(addon_id)
            addon_versions[addon_id] = version
    # Route repository refreshes through the Pages-hosted feed as well.
    for addon in root.findall("addon[@id='repository.nova']"):
        for directory in addon.findall("extension[@point='xbmc.addon.repository']/dir"):
            info = directory.find("info")
            checksum = directory.find("checksum")
            datadir = directory.find("datadir")
            if info is not None:
                info.text = f"{BASE}{kodi_branch}/addons.xml"
            if checksum is not None:
                checksum.text = f"{BASE}{kodi_branch}/addons.xml.md5"
            if datadir is not None:
                datadir.text = f"{BASE}{kodi_branch}/"
    xml_data = ET.tostring(root, encoding="UTF-8", xml_declaration=True)
    write_bytes(SITE / kodi_branch / "addons.xml", xml_data)
    write_bytes(SITE / kodi_branch / "addons.xml.md5", (md5(xml_data) + "\n").encode("ascii"))
    catalogs[kodi_branch] = require_ids

# Copy each catalogued add-on's complete published directory (package ZIP,
# checksum, icon/fanart and changelog) from the validated source repository.
for kodi_branch, ids in catalogs.items():
    for addon_id in sorted(ids):
        prefix = f"{kodi_branch}/{addon_id}/"
        files = [path for path in paths if path.startswith(prefix)]
        for path in files:
            data = fetch(f"{UPSTREAM}/{path}")
            write_bytes(SITE / path, data)

# The single downloadable bootstrap repository ZIP points at this Pages site.
repo_folder = SITE / REPO_ID
repo_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<addon id="repository.nova" name="NOVA Repository" version="{REPO_VERSION}" provider-name="skinmteam">
  <requires><import addon="xbmc.addon" version="12.0.0"/></requires>
  <extension point="xbmc.addon.repository" name="NOVA Repository">
    <dir minversion="20.0.0" maxversion="20.99.999">
      <info compressed="false">{BASE}nexus/addons.xml</info>
      <checksum>{BASE}nexus/addons.xml.md5</checksum>
      <datadir zip="true">{BASE}nexus/</datadir>
    </dir>
    <dir minversion="21.0.0">
      <info compressed="false">{BASE}omega/addons.xml</info>
      <checksum>{BASE}omega/addons.xml.md5</checksum>
      <datadir zip="true">{BASE}omega/</datadir>
    </dir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="en_GB">NOVA Repository — Visocinevs and compatible Kodi skins</summary>
    <summary lang="pt_BR">NOVA Repository — Visocinevs e skins compatíveis com Kodi</summary>
    <description lang="en_GB">Install this repository once. Kodi will show compatible skins and automatically resolve declared add-on dependencies from the selected catalogue.</description>
    <description lang="pt_BR">Instale este repositório uma vez. O Kodi exibirá as skins compatíveis e resolverá automaticamente as dependências declaradas no catálogo selecionado.</description>
    <platform>all</platform><license>MIT</license>
    <website>https://skinmteam.github.io/skin.nova/</website>
    <source>https://github.com/skinmteam/skin.nova.cine</source>
    <assets><icon>icon.png</icon><fanart>fanart.jpg</fanart></assets>
  </extension>
</addon>
"""
write_bytes(repo_folder / "addon.xml", repo_xml.encode("utf-8"))
for name in ("icon.png", "fanart.jpg"):
    write_bytes(repo_folder / name, fetch(f"{UPSTREAM}/{name}"))
bootstrap = SITE / f"{REPO_ID}-{REPO_VERSION}.zip"
zip_folder(repo_folder, bootstrap, REPO_ID)
write_bytes(Path(str(bootstrap) + ".md5"), (md5(bootstrap.read_bytes())).encode("ascii"))
write_bytes(Path(str(bootstrap) + ".sha256"), (hashlib.sha256(bootstrap.read_bytes()).hexdigest() + "\\n").encode("ascii"))

# Publish the bootstrap ZIP in the selected Kodi datadirs too, matching the
# repository add-on metadata and allowing repository self-update.
for branch in ("nexus", "omega"):
    destination = SITE / branch / REPO_ID
    shutil.copytree(repo_folder, destination, dirs_exist_ok=True)
    shutil.copy2(bootstrap, destination / bootstrap.name)
    shutil.copy2(Path(str(bootstrap) + ".md5"), Path(str(destination / bootstrap.name) + ".md5"))
    shutil.copy2(Path(str(bootstrap) + ".sha256"), Path(str(destination / bootstrap.name) + ".sha256"))

# Validate feed XML, every package ZIP and exact skin/dependency entries.
for branch in ("nexus", "omega"):
    feed = ET.parse(SITE / branch / "addons.xml").getroot()
    skin = feed.find("addon[@id='skin.visocinevs']")
    if skin is None or skin.attrib.get("version") != "1.0.6":
        raise SystemExit(f"{branch}: Visocinevs 1.0.6 missing from catalog")
    imports = {node.attrib.get("addon"): node.attrib.get("version") for node in skin.findall("requires/import")}
    expected_gui = "5.16.0" if branch == "nexus" else "5.17.0"
    expected_imports = {"xbmc.gui": expected_gui, **TMDB_DEPENDENCIES}
    if imports != expected_imports:
        raise SystemExit(f"{branch}: wrong GUI/TMDb dependencies: {imports}")
    for addon_id in catalogs[branch]:
        version = addon_versions[addon_id]
        package = SITE / branch / addon_id / f"{addon_id}-{version}.zip"
        if not package.is_file():
            raise SystemExit(f"Missing catalogued package: {package}")
        with zipfile.ZipFile(package) as archive:
            if archive.testzip() is not None:
                raise SystemExit(f"Corrupt package: {package}")
    print(f"{branch}: feed, Visocinevs dependency and all catalogued ZIPs verified")

# One obvious download, with straightforward installation steps in Portuguese.
index = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NOVA Repository — Kodi</title>
<style>
body{margin:0;background:#05070b;color:#f5f7fb;font:16px/1.6 system-ui,sans-serif}
main{max-width:760px;margin:8vh auto;padding:28px}
h1{font-size:clamp(2rem,6vw,3.4rem);margin:.2em 0;color:#1684ff}
.card{background:#101722;border:1px solid #263348;border-radius:18px;padding:24px;margin:24px 0}
a.download{display:inline-block;background:#126df5;color:white;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:12px}
small{color:#aab7c8}li{margin:.65em 0}
</style></head>
<body><main>
<h1>NOVA Repository</h1>
<p>Instale o repositório uma vez. Depois, escolha a skin Visocinevs diretamente dentro do Kodi.</p>
<section class="card">
<h2>Instalador único</h2>
<p><strong>NOVA Repository 1.0.4</strong></p>
<a class="download" href="repository.nova-1.0.4.zip">Baixar repository.nova-1.0.4.zip</a>
<p><small>Este ZIP adiciona o catálogo ao Kodi. Ao instalar a Visocinevs 1.0.6, o Kodi também instala os scrapers TMDb de filmes e séries e suas dependências. Mantenha habilitado o repositório oficial Kodi Add-on Repository.</small></p>
</section>
<h2>Como instalar</h2>
<ol>
<li>No Kodi, habilite <strong>Fontes desconhecidas</strong> em Configurações → Sistema → Add-ons.</li>
<li>Baixe o ZIP acima para o dispositivo.</li>
<li>Abra Add-ons → Instalar de um arquivo ZIP e selecione <strong>repository.nova-1.0.4.zip</strong>.</li>
<li>Depois vá a Add-ons → Instalar do repositório → <strong>NOVA Repository</strong> → Aparência → Skin.</li>
<li>Escolha <strong>Visocinevs 1.0.6</strong> e pressione Instalar.</li>
</ol>
<p>O catálogo seleciona os pacotes compatíveis com Kodi Nexus 20, Omega 21 e Piers 22. A instalação solicita automaticamente The Movie Database Python para filmes e TMDb TV Shows para séries. O repositório oficial do Kodi fornece esses complementos e resolve também as dependências internas deles.</p>
<p><a href="https://github.com/skinmteam/skin.nova.cine">Código-fonte e validações no GitHub</a></p>
</main></body></html>
"""
write_bytes(SITE / "index.html", index.encode("utf-8"))
print("GitHub Pages prepared: only repository.nova-1.0.4.zip is advertised; feed and all catalog packages are staged.")
