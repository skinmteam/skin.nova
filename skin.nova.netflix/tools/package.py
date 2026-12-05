from pathlib import Path
import zipfile, hashlib, shutil, xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
site = Path("site")
repo = site / "skin.nova.netflix" / "repository.nova"
repo.mkdir(parents=True, exist_ok=True)
version = ET.parse(root / "addon.xml").getroot().attrib["version"]
skin_zip = site / "downloads" / f"skin.nova.netflix-{version}.zip"
skin_zip.parent.mkdir(parents=True, exist_ok=True)

# Build Kodi skin archive with the addon folder at ZIP root.
with zipfile.ZipFile(skin_zip, "w", zipfile.ZIP_DEFLATED) as archive:
    for file in root.rglob("*"):
        if file.is_file() and file.name != "README.md":
            archive.write(file, file.relative_to(root.parent))

shutil.copy2(skin_zip, repo / skin_zip.name)
base = "https://skinmteam.github.io/skin.nova/skin.nova.netflix/repository.nova/"
repository_addon = f"""<?xml version="1.0" encoding="UTF-8"?>
<addon id="repository.nova" name="Nova Repository" version="1.0.0" provider-name="skinmteam">
  <extension point="xbmc.addon.repository">
    <info>{base}addons.xml</info>
    <checksum>{base}addons.xml.md5</checksum>
    <datadir zip="true">{base}</datadir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary>Nova Kodi Repository</summary>
    <description>Repository for the Nova skin</description>
    <platform>all</platform>
    <license>GPL-2.0-or-later</license>
  </extension>
</addon>
"""
repository_folder = repo / "repository.nova"
repository_folder.mkdir(exist_ok=True)
(repository_folder / "addon.xml").write_text(repository_addon, encoding="utf-8")
with zipfile.ZipFile(repo / "repository.nova-1.0.0.zip", "w", zipfile.ZIP_DEFLATED) as archive:
    archive.write(repository_folder / "addon.xml", "repository.nova/addon.xml")

addons_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<addons>
  <addon id="skin.nova.netflix" name="Nova Netflix-style" version="{version}" provider-name="skinmteam">
    <requires><import addon="xbmc.gui" version="5.15.0"/></requires>
    <extension point="xbmc.gui.skin" defaultresolution="1080i" default="Home.xml"/>
    <extension point="xbmc.addon.metadata">
      <summary>Nova Kodi Skin</summary>
      <description>Original Portuguese streaming interface</description>
      <platform>all</platform>
      <license>GPL-2.0-or-later</license>
    </extension>
    <source>{base}skin.nova.netflix-{version}.zip</source>
  </addon>
</addons>
"""
(repo / "addons.xml").write_text(addons_xml, encoding="utf-8")
(repo / "addons.xml.md5").write_text(hashlib.md5((repo / "addons.xml").read_bytes()).hexdigest(), encoding="ascii")
(repo / "index.html").write_text(
    '<!doctype html><html lang="pt-BR"><meta charset="utf-8">'
    '<title>Nova Repository Kodi</title><body><h1>Nova Repository</h1>'
    '<p>Instalador do repositório Kodi.</p>'
    '<a href="repository.nova-1.0.0.zip">Baixar ZIP do repositório</a></body></html>',
    encoding="utf-8"
)

(site / "skin.nova.netflix").mkdir(exist_ok=True)
for filename in ("icon.png", "fanart.jpg"):
    shutil.copy2(root / filename, site / "skin.nova.netflix" / filename)

# Accessible, responsive landing page; no external assets or scripts.
(site / "index.html").write_text(f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#101014">
<title>Nova • Skin Kodi</title>
<style>
:root{{color-scheme:dark;--bg:#101014;--panel:#1d1d24;--red:#e50914;--muted:#b9b9c2}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(ellipse at 80% 0,#382027 0,transparent 42%),var(--bg);color:#fff;font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}}
main{{max-width:860px;margin:auto;padding:clamp(22px,6vw,64px) 20px}}
.brand{{display:flex;align-items:center;gap:12px;font-weight:800;letter-spacing:.08em}}.dot{{width:12px;height:12px;border-radius:3px;background:var(--red);box-shadow:0 0 18px #e5091480}}
h1{{font-size:clamp(2rem,7vw,4.3rem);line-height:1.05;margin:36px 0 14px;letter-spacing:-.04em}}h1 span{{color:var(--red)}}
.lead{{color:var(--muted);max-width:650px;font-size:1.08rem}}
.panel{{margin:28px 0;padding:clamp(18px,4vw,30px);background:#1b1b22;border:1px solid #363640;border-radius:18px;box-shadow:0 18px 50px #0004}}
.panel h2{{margin:0 0 8px;font-size:1.35rem}}.panel p{{color:var(--muted);margin:0 0 18px}}
.actions{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}
a.button{{display:block;text-align:center;text-decoration:none;padding:15px 18px;border-radius:10px;background:var(--red);color:white;font-weight:750}}
a.secondary{{background:#303039;border:1px solid #555560}}a.button:focus-visible{{outline:3px solid white;outline-offset:3px}}
.steps{{padding-left:22px;color:#e5e5eb}}.steps li{{margin:9px 0}}code{{overflow-wrap:anywhere;background:#292930;padding:3px 6px;border-radius:5px}}
footer{{margin-top:32px;color:#858590;font-size:.9rem}}footer a{{color:#c6c6d0}}
</style></head>
<body><main>
<div class="brand"><span class="dot"></span>NOVA <span style="color:#aaa">/ KODI</span></div>
<h1>Uma nova forma<br>de assistir <span>em casa.</span></h1>
<p class="lead">Interface original para Kodi inspirada na experiência dos serviços de streaming. Em português, sem PIN e sem DOF.</p>
<section class="panel"><h2>Instalar no Kodi</h2><p>Recomendado: instale primeiro o repositório. Ele permite receber as versões disponibilizadas da skin.</p>
<div class="actions"><a class="button" href="skin.nova.netflix/repository.nova/repository.nova-1.0.0.zip">Baixar repositório Kodi (.zip)</a>
<a class="button secondary" href="downloads/skin.nova.netflix-{version}.zip">Baixar skin diretamente (.zip)</a></div></section>
<section class="panel"><h2>Como instalar</h2><ol class="steps"><li>No Kodi, abra <strong>Configurações → Add-ons</strong>.</li><li>Escolha <strong>Instalar de um arquivo ZIP</strong> e selecione o ZIP do repositório baixado.</li><li>Entre em <strong>Instalar do repositório → Nova Repository → Aparência → Skin</strong>.</li><li>Selecione Nova e confirme a troca de skin.</li></ol><p>Se o Kodi bloquear instalação de arquivos desconhecidos, habilite essa permissão em Configurações → Sistema → Add-ons.</p></section>
<footer>Projeto gratuito e independente. <a href="https://github.com/skinmteam/skin.nova">Código e histórico no GitHub</a>.</footer>
</main></body></html>
""", encoding="utf-8")
