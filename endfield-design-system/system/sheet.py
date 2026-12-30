"""sheet.py : pack sprites/s-<scene>.jpg into sprites/scenes.jpg, 7 across, in the order of scene-names.js."""
import re,os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));s=open(D+'/scene-names.js').read();s=s[s.index('const G='):s.index('EF.sceneGroups')]
K=re.findall(r"\['(\w+)','[^']*','[^']*'\]",s);W,H=400,225;o=Image.new('RGB',(W*7,H*-(-len(K)//7)))
for i,k in enumerate(K):o.paste(Image.open(f'{D}/sprites/s-{k}.jpg').convert('RGB').resize((W,H),3),(i%7*W,i//7*H))
o.save(D+'/sprites/scenes.jpg',quality=84);print(len(K),o.size)
