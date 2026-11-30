# Saco de Z-Anatomy solo los organos del sistema respiratorio, los junto en
# cinco piezas y las exporto como FBX para Unreal. Tambien guardo un .blend
# con todo y una vista previa desde arriba (como la vera el proyector).
#
# Uso: Blender -b --python exportar_organos.py -- VisceralSystem100.fbx MuscularSystem100.fbx carpeta_salida
import bpy, sys, os, re, mathutils

args = sys.argv[sys.argv.index('--') + 1:]
visceral, muscular, salida = args
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=visceral)
bpy.ops.import_scene.fbx(filepath=muscular)

# Que objetos van en cada pieza (por nombre de Z-Anatomy)
grupos = {
    'Pulmon_Derecho':    lambda n: re.fullmatch(r'(Superior|Middle|Inferior) lobe of right lung', n),
    'Pulmon_Izquierdo':  lambda n: re.fullmatch(r'(Superior|Inferior) lobe of left lung', n),
    'Traquea_Bronquios': lambda n: n == 'Trachea' or 'bronch' in n.lower(),
    'Vias_Superiores':   lambda n: n in ('Mucosa of nasal cavity', 'Nasopharynx', 'Oropharynx', 'Laryngopharynx', 'Epiglottis'),
    'Diafragma':         lambda n: n == 'Diaphragm',
}

# Los objetos que terminan en .j son etiquetas vacias de Z-Anatomy, no geometria
# Guardo solo nombres: al unir objetos, Blender borra los demas y las referencias dejan de servir
mallas = [o.name for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 8]
piezas = {}
for nombre, cond in grupos.items():
    objs = [bpy.data.objects[n] for n in mallas if cond(n) and n in bpy.data.objects]
    print(nombre, len(objs), 'objetos')
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    # Quito padres y modificadores para que cada pieza quede limpia
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    p = bpy.context.view_layer.objects.active
    p.name = p.data.name = nombre
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    piezas[nombre] = p

# Borro todo lo que no es respiratorio
for o in list(bpy.data.objects):
    if o.name not in piezas:
        bpy.data.objects.remove(o, do_unlink=True)

# Centro todo el conjunto en el origen, usando la traquea como referencia en X/Y
# y la base de los pulmones como Z=0, para que en Unreal sea facil de acomodar
pts = [p.matrix_world @ mathutils.Vector(c) for p in piezas.values() for c in p.bound_box]
minv = mathutils.Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
maxv = mathutils.Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
centro = (minv + maxv) / 2
for p in piezas.values():
    p.data.transform(mathutils.Matrix.Translation(-centro))
    # El origen de cada pieza en su propio centro, para animar escala desde ahi
    bpy.context.view_layer.objects.active = p
    bpy.ops.object.select_all(action='DESELECT'); p.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
print('tamano del conjunto (unidades de Blender):', tuple(round(x, 3) for x in (maxv - minv)))

os.makedirs(salida, exist_ok=True)

# Vista previa de frente con colores por pieza
colores = {'Pulmon_Derecho': (0.2, 0.6, 1, 1), 'Pulmon_Izquierdo': (0.2, 0.6, 1, 1),
           'Traquea_Bronquios': (0.9, 0.9, 1, 1), 'Vias_Superiores': (1, 0.6, 0.3, 1), 'Diafragma': (1, 0.3, 0.4, 1)}
for n, p in piezas.items():
    p.color = colores[n]
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.color_type = 'OBJECT'
sc.render.resolution_x, sc.render.resolution_y = 800, 1000
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
d = maxv - minv
cam.data.ortho_scale = max(d.x, d.z) * 1.15
cam.location = (0, -max(d) * 3, 0)
cam.rotation_euler = (1.5708, 0, 0)
sc.render.filepath = os.path.join(salida, 'vista_previa.png')
bpy.ops.render.render(write_still=True)

# Acuesto los organos como el maniqui: giro -90 grados en X para que la cara
# anterior (el pecho) quede hacia arriba (+Z) y la cabeza hacia +Y de Blender,
# que en Unreal es -Y, o sea a la izquierda de una camara que mira hacia abajo.
# Lo aplico a la geometria y a la posicion, sin dejar rotacion en el objeto.
giro = mathutils.Matrix.Rotation(-1.5708, 4, 'X')
for p in piezas.values():
    p.data.transform(giro)
    p.location = giro @ p.location
for nombre, p in piezas.items():
    bpy.ops.object.select_all(action='DESELECT'); p.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(salida, nombre + '.fbx'), use_selection=True,
                             apply_unit_scale=True, object_types={'MESH'}, mesh_smooth_type='FACE')
bpy.data.objects.remove(cam, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(salida, 'sistema_respiratorio.blend'))
