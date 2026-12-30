from pathlib import Path
import re
root=Path(__file__).resolve().parent.parent
s=(root/'blood/src/cloud_art.blood').read_text()
head=re.search(r'let svg = "(.*)"',s).group(1)
tail=re.findall(r'svg.push\("(.*)"\)',s)[-1]
items=[]
for i in range(24):
    x=(i*191+129)%1600;y=(i*83+77)%650;rx=85+(i*17)%135;ry=35+(i*11)%70
    items.append(f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}'/>")
(root/'assets/clouds.svg').write_text(head+''.join(items)+tail)
