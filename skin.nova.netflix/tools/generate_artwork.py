from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
r=Path(__file__).resolve().parents[1];m=r/'media';m.mkdir(exist_ok=True);w,h=1920,1080
im=Image.new('RGB',(w,h));p=im.load()
for y in range(h):
 for x in range(w):
  g=max(0,1-math.sqrt(((x-1450)/1000)**2+((y-260)/750)**2));p[x,y]=(int(8+15*g),int(8+2*g),int(12+3*g))
im.save(m/'background.png',optimize=True)
f=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(f)
for x in range(w):d.line((x,0,x,h),fill=(0,0,0,int(215*(1-x/w))))
f.save(m/'hero_fade.png',optimize=True)
for n,c in [('button.png',(30,30,32,230)),('button_focus.png',(229,9,20,255)),('focus_border.png',(229,9,20,255)),('osd_panel.png',(10,10,12,235))]:Image.new('RGBA',(8,8),c).save(m/n)
logo=Image.new('RGBA',(500,140));d=ImageDraw.Draw(logo)
try:font=ImageFont.truetype('DejaVuSans-Bold.ttf',100)
except:font=ImageFont.load_default()
d.text((5,10),'NOVA',font=font,fill=(229,9,20,255));logo.save(m/'logo.png');logo.resize((256,72)).save(r/'icon.png');im.resize((1280,720)).save(r/'fanart.jpg',quality=86)