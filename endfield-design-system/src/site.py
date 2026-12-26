"""site.py page.src.html out.html [picture folder]: inline kit, icons, pictures and a font subset, so the page is one portable file."""
import sys, re, base64, json, glob, os, subprocess, tempfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); s = open(sys.argv[1]).read(); b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
ic = {os.path.basename(f)[:-4]: ''.join(re.findall(r'<path[^>]*>', open(f).read())) for f in glob.glob(R+'/icons/*.svg')}
js = open(R+'/kit/ef.js').read(); txt = ''.join(sorted(set(s+js+'0123456789'))); css = ''; tmp = tempfile.mkdtemp()
def sub(j):
    f, w = j; o = f'{tmp}/{f}{w}.woff2'; src = glob.glob(os.path.expanduser(f'~/.fonts/{f}_{w}*.ttf'))[0]
    subprocess.run(['pyftsubset', src, '--text='+txt, '--flavor=woff2', '--layout-features=*', '--output-file='+o], check=True); fam = 'Outfit' if f == 'Outfit' else 'Noto Sans KR'
    return f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(data:font/woff2;base64,{b64(o)})}}'
from concurrent.futures import ThreadPoolExecutor
css = ''.join(ThreadPoolExecutor(4).map(sub, [('NotoSansKR', w) for w in (400, 500, 700, 800)]+[('Outfit', w) for w in (300, 500, 600, 700, 800, 900)]))
s = re.sub(r'ICON_([\w-]+)', lambda m: ic[m[1]], s).replace('/*ICONS*/{}', json.dumps({k: v for k, v in ic.items() if f"'{k}'" in s}))
s = re.sub(r'IMG_(\w+)', lambda m: 'data:image/jpeg;base64,'+b64(f'{R}/examples/img/{m[1].lower()}.jpg'), s)
if len(sys.argv) > 3:  # ASSET_name.ext: pictures kept outside the repository
    if '/*WORLD*/' in s:  # bundled script, see examples/site/shu-3d/build.sh
        s = s.replace('/*WORLD*/', open(f'{sys.argv[3]}/world.js').read())
    s = re.sub(r'ASSET_([\w-]+\.(webp|png|jpg))', lambda m: f'data:image/{"jpeg" if m[2] == "jpg" else m[2]};base64,'+b64(f'{sys.argv[3]}/{m[1]}'), s)
s = s.replace('<!--KIT-->', f'<style>{css}{open(R+"/kit/ef.css").read()}</style><script>{js}</script>'); open(sys.argv[2], 'w').write(s); print(len(s)//1024, 'KB')
