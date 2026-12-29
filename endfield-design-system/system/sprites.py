"""sprites.py matrix-dir: rebuild the Studio's small previews from matrix.js output"""
import sys
import re
from PIL import Image
from concurrent.futures import ProcessPoolExecutor as P
M=sys.argv[1];O=re.findall(r"^def\('(\w+)'",open('forms.js').read(),re.M);L=re.findall(r"lookOrder=\[(.*?)\]",open('looks-d.js').read())[0].replace("'",'').split(',')
def g(l):
    o=Image.new('RGB',(1600,540))
    for i,f in enumerate(O):o.paste(Image.open(f'{M}/wide-{l}-{f}.jpg').convert('RGB').resize((320,180),3),(i%5*320,i//5*180))
    o.save(f'sprites/{l}.jpg',quality=80)
with P(4) as p:list(p.map(g,sys.argv[2].split(',') if len(sys.argv)>2 else L))
