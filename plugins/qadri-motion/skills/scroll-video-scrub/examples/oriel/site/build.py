# python3 -I build.py <media dir> <out.html>
import base64, subprocess, sys, os
media, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
js = subprocess.run(['npx', 'esbuild', os.path.join(here, 'main.ts'), '--bundle', '--minify', '--format=iife',
    '--alias:gsap/ScrollTrigger=' + os.path.join(here, 'shim/st.ts'), '--alias:gsap=' + os.path.join(here, 'shim/gsap.ts')],
    capture_output=True, text=True, check=True, cwd=here).stdout
def uri(name):
    mime = 'video/mp4' if name.endswith('.mp4') else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(open(os.path.join(media, name), 'rb').read()).decode()
html = open(os.path.join(here, 'page.src.html')).read()
for key, name in {'ARRIVAL_MP4': 'arrival.mp4', 'ARRIVAL_PORTRAIT_MP4': 'arrival-portrait.mp4', 'ARRIVAL_JPG': 'arrival.jpg',
                  'ARRIVAL_PORTRAIT_JPG': 'arrival-portrait.jpg', 'NIGHT_MP4': 'night.mp4', 'NIGHT_PORTRAIT_MP4': 'night-portrait.mp4',
                  'NIGHT_JPG': 'night.jpg', 'NIGHT_PORTRAIT_JPG': 'night-portrait.jpg', 'CLOSE_JPG': 'close.jpg'}.items():
    html = html.replace('{{%s}}' % key, uri(name))
html = html.replace('{{MAIN_JS}}', js.replace('</script', '<\\/script'))
assert '{{' not in html
open(out, 'w').write(html)
print(out, round(len(html) / 1e6, 2), 'MB (limit 16 MB)')
