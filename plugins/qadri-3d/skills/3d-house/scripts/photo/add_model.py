"""Bring a CC0 model from Poly Haven into assets/models, small enough for the web.
usage: BL add_model.py <asset id> [most triangles, 6000] [texture px, 512]"""
import base64, json, os, struct, subprocess, sys, tempfile, urllib.request as u
import bpy
n = sys.argv[1]; tris = int(sys.argv[2]) if len(sys.argv) > 2 else 6000; px = int(sys.argv[3]) if len(sys.argv) > 3 else 512
get = lambda x: u.urlopen(u.Request(x, headers={'User-Agent': 'asset-fetch'}), timeout=100).read(); g = json.loads(get('https://api.polyhaven.com/files/' + n))['gltf']['1k']['gltf']; d = tempfile.mkdtemp()
for k, v in {**{k: v['url'] for k, v in g['include'].items()}, n + '.gltf': g['url']}.items():
    p = os.path.normpath(os.path.join(d, k)); assert p.startswith(d + os.sep), k; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(get(v))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{d}/{n}.gltf'); M = [o for o in bpy.data.objects if o.type == 'MESH']; T = sum(len(p.vertices) - 2 for o in M for p in o.data.polygons)
if T > tris:
    for o in M: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / T
for i in bpy.data.images:
    if i.size[0] > px: i.scale(px, px)
bpy.ops.export_scene.gltf(filepath=f'{d}/o.glb', export_format='GLB', export_apply=True, export_image_format='WEBP', export_image_quality=78, export_tangents=False)
b = open(f'{d}/o.glb', 'rb').read(); a = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + a]); q = 20 + a; c = struct.unpack('<I', b[q:q + 4])[0]
j['buffers'][0] = {'byteLength': j['buffers'][0]['byteLength'], 'uri': 'data:application/octet-stream;base64,' + base64.b64encode(b[q + 8:q + 8 + c]).decode()}
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/models', n + '.json'); json.dump(j, open(o, 'w'), separators=(',', ':')); D = [max((ob.matrix_world @ __import__('mathutils').Vector(c))[i] for ob in M for c in ob.bound_box) - min((ob.matrix_world @ __import__('mathutils').Vector(c))[i] for ob in M for c in ob.bound_box) for i in (0, 2, 1)]
print(n, f'{os.path.getsize(o) // 1024} KB, was {T} triangles, size (w h d)', [round(v, 2) for v in D], j.get('extensionsUsed'))
