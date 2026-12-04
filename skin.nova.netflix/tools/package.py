from pathlib import Path
import zipfile,hashlib,shutil,xml.etree.ElementTree as ET
r=Path(__file__).resolve().parents[1];s=Path('site');rep=s/'skin.nova.netflix/repository.nova';rep.mkdir(parents=True,exist_ok=True);v=ET.parse(r/'addon.xml').getroot().attrib['version'];zpath=s/'downloads'/f'skin.nova.netflix-{v}.zip';zpath.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for f in r.rglob('*'):
  if f.is_file() and f.name!='README.md':z.write(f,f.relative_to(r.parent))
shutil.copy2(zpath,rep/f'skin.nova.netflix-{v}.zip')
base='https://skinmteam.github.io/skin.nova/skin.nova.netflix/repository.nova/'
addon=f'''<?xml version="1.0"?><addon id="repository.nova" name="Nova Repository" version="1.0.0" provider-name="skinmteam"><extension point="xbmc.addon.repository"><info>{base}addons.xml</info><checksum>{base}addons.xml.md5</checksum><datadir zip="true">{base}</datadir></extension><extension point="xbmc.addon.metadata"><summary>Nova Kodi Repository</summary><description>Nova Skin</description><platform>all</platform><license>GPL-2.0-or-later</license></extension></addon>'''
(rep/'repository.nova').mkdir(exist_ok=True);(rep/'repository.nova/addon.xml').write_text(addon)
with zipfile.ZipFile(rep/'repository.nova-1.0.0.zip','w',zipfile.ZIP_DEFLATED) as z:z.write(rep/'repository.nova/addon.xml','repository.nova/addon.xml')
c=f'''<?xml version="1.0"?><addons><addon id="skin.nova.netflix" name="Nova Netflix-style" version="{v}" provider-name="skinmteam"><requires><import addon="xbmc.gui" version="5.15.0"/></requires><extension point="xbmc.gui.skin" defaultresolution="1080i" default="Home.xml"/><extension point="xbmc.addon.metadata"><summary>Nova Kodi Skin</summary><description>Original Portuguese streaming interface</description><platform>all</platform><license>GPL-2.0-or-later</license></extension><source>{base}skin.nova.netflix-{v}.zip</source></addon></addons>'''
(rep/'addons.xml').write_text(c);(rep/'addons.xml.md5').write_text(hashlib.md5((rep/'addons.xml').read_bytes()).hexdigest());(rep/'index.html').write_text('<h1>Nova Kodi Repository</h1><a href="repository.nova-1.0.0.zip">Repository ZIP</a>')
(s/'skin.nova.netflix').mkdir(exist_ok=True)
for n in ('icon.png','fanart.jpg'):shutil.copy2(r/n,s/'skin.nova.netflix'/n)
(s/'index.html').write_text(f'<h1>Nova Netflix-style Kodi Skin</h1><a href="skin.nova.netflix/repository.nova/repository.nova-1.0.0.zip">Kodi Repository ZIP</a><br><a href="downloads/skin.nova.netflix-{v}.zip">Skin ZIP</a>')