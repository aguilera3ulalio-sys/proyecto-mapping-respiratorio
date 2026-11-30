# Arma toda la escena del mapping del sistema respiratorio dentro de Unreal:
# importa los organos y la narracion, crea el material emisivo, la camara
# cenital, el Post Process y la Level Sequence de 2:05 con la respiracion.
#
# Se corre con el editor (el modo sin ventana no tiene mundo donde poner actores):
#   UnrealEditor MappingRespiratorio.uproject -ExecutePythonScript=Scripts/crear_escena.py
# Se puede correr las veces que haga falta: reemplaza lo que haya creado antes.
import math
import os
import unreal

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
MODELOS = os.path.join(RAIZ, 'modelos')
NARRACION = os.path.join(RAIZ, 'audio', 'narracion.wav')

FPS = 30
DURACION = 125  # segundos, igual que la animacion y el guion
ESCENAS = [0, 15, 35, 55, 80, 105]

herr = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    unreal.log_warning('[Respiracion] ' + msg)


def crear(nombre, carpeta, clase, fabrica):
    # Si el asset ya existe de una corrida anterior lo reutilizo en lugar de duplicarlo
    ruta = carpeta + '/' + nombre
    if eal.does_asset_exist(ruta):
        return eal.load_asset(ruta)
    return herr.create_asset(nombre, carpeta, clase, fabrica)


# ---------------------------------------------------------------- importar
def importar(archivo, destino, es_malla):
    tarea = unreal.AssetImportTask()
    tarea.filename = archivo
    tarea.destination_path = destino
    tarea.automated = True
    tarea.replace_existing = True
    tarea.save = True
    if es_malla:
        op = unreal.FbxImportUI()
        op.import_mesh = True
        op.import_materials = False
        op.import_textures = False
        op.import_as_skeletal = False
        op.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        op.static_mesh_import_data.combine_meshes = True
        op.static_mesh_import_data.generate_lightmap_u_vs = False
        op.static_mesh_import_data.auto_generate_collision = False
        tarea.options = op
    herr.import_asset_tasks([tarea])
    return [eal.load_asset(p) for p in tarea.imported_object_paths]


ORGANOS = ['Vias_Superiores', 'Traquea_Bronquios', 'Pulmon_Derecho', 'Pulmon_Izquierdo', 'Diafragma']
mallas = {}
for nombre in ORGANOS:
    mallas[nombre] = importar(os.path.join(MODELOS, nombre + '.fbx'), '/Game/Organos', True)[0]
    log('importado ' + nombre)
sonido = importar(NARRACION, '/Game/Audio', False)[0]


# --------------------------------------------------------------- materiales
# Una coleccion de parametros guarda el brillo de cada grupo de organos y el
# nivel de oxigeno; la secuencia anima estos valores y todos los materiales
# los leen al mismo tiempo.
CANALES = ['BrilloVias', 'BrilloTraquea', 'BrilloPulmones', 'BrilloDiafragma', 'Oxigeno']
mpc = crear('MPC_Respiracion', '/Game/Materiales', unreal.MaterialParameterCollection,
                        unreal.MaterialParameterCollectionFactoryNew())
escalares = []
for c in CANALES:
    p = unreal.CollectionScalarParameter()
    p.set_editor_property('parameter_name', c)
    p.set_editor_property('default_value', 0.0)
    escalares.append(p)
mpc.set_editor_property('scalar_parameters', escalares)
eal.save_loaded_asset(mpc)

mat = crear('M_Organo', '/Game/Materiales', unreal.Material, unreal.MaterialFactoryNew())
# Unlit opaco: brilla por si solo, sin luces. (El aditivo translucido en esta Mac
# solo dibujaba una franja de los organos.)
mel.delete_all_material_expressions(mat)
mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('blend_mode', unreal.BlendMode.BLEND_OPAQUE)
mat.set_editor_property('two_sided', True)


def nodo(clase, x, y, **props):
    n = mel.create_material_expression(mat, clase, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def une(a, b, entrada, salida=''):
    mel.connect_material_expressions(a, salida, b, entrada)


def mult(a, b, x, y):
    m = nodo(unreal.MaterialExpressionMultiply, x, y)
    une(a, m, 'A'); une(b, m, 'B')
    return m


def suma(a, b, x, y):
    s = nodo(unreal.MaterialExpressionAdd, x, y)
    une(a, s, 'A'); une(b, s, 'B')
    return s


# Brillo = suma de (brillo del canal * peso del organo); cada instancia pone en 1
# solo el peso de su grupo, asi un solo material sirve para todos los organos.
total = None
for i, c in enumerate(CANALES[:4]):
    canal = nodo(unreal.MaterialExpressionCollectionParameter, -1400, i * 160,
                 collection=mpc, parameter_name=c)
    peso = nodo(unreal.MaterialExpressionScalarParameter, -1400, i * 160 + 70,
                parameter_name='Peso' + c[6:], default_value=0.0)
    m = mult(canal, peso, -1150, i * 160)
    total = m if total is None else suma(total, m, -950, i * 160)

oxi = nodo(unreal.MaterialExpressionCollectionParameter, -1400, 700, collection=mpc, parameter_name='Oxigeno')
usa = nodo(unreal.MaterialExpressionScalarParameter, -1400, 780, parameter_name='UsaOxigeno', default_value=0.0)
alfa = mult(oxi, usa, -1150, 720)
col_a = nodo(unreal.MaterialExpressionVectorParameter, -1150, 850, parameter_name='Color',
             default_value=unreal.LinearColor(0.2, 0.6, 1.0, 1.0))
col_b = nodo(unreal.MaterialExpressionVectorParameter, -1150, 1000, parameter_name='ColorOxigeno',
             default_value=unreal.LinearColor(1.0, 0.15, 0.2, 1.0))
lerp = nodo(unreal.MaterialExpressionLinearInterpolate, -900, 900)
une(col_a, lerp, 'A'); une(col_b, lerp, 'B'); une(alfa, lerp, 'Alpha')

# Borde mas brillante que el centro (Fresnel): da volumen sin necesidad de luces
fres = nodo(unreal.MaterialExpressionFresnel, -1150, 1150, exponent=2.5, base_reflect_fraction=0.0)
k_borde = nodo(unreal.MaterialExpressionConstant, -1150, 1260, r=1.6)
k_base = nodo(unreal.MaterialExpressionConstant, -1150, 1330, r=0.35)
borde = suma(mult(fres, k_borde, -950, 1150), k_base, -800, 1150)
intensidad = nodo(unreal.MaterialExpressionScalarParameter, -800, 1300, parameter_name='Intensidad', default_value=2.0)

emisivo = mult(mult(mult(lerp, total, -650, 900), borde, -500, 1000), intensidad, -350, 1000)
mel.connect_material_property(emisivo, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(mat)
eal.save_loaded_asset(mat)

COLORES = {
    'Vias_Superiores':   ((1.00, 0.55, 0.20), 'Vias', 0),
    'Traquea_Bronquios': ((0.60, 0.90, 1.00), 'Traquea', 0),
    'Pulmon_Derecho':    ((0.15, 0.55, 1.00), 'Pulmones', 1),
    'Pulmon_Izquierdo':  ((0.15, 0.55, 1.00), 'Pulmones', 1),
    'Diafragma':         ((1.00, 0.25, 0.45), 'Diafragma', 0),
}
instancias = {}
for nombre, (rgb, canal, usa_oxi) in COLORES.items():
    mi = crear('MI_' + nombre, '/Game/Materiales', unreal.MaterialInstanceConstant,
                           unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, mat)
    mel.set_material_instance_vector_parameter_value(mi, 'Color', unreal.LinearColor(*rgb, 1.0))
    mel.set_material_instance_scalar_parameter_value(mi, 'Peso' + canal, 1.0)
    mel.set_material_instance_scalar_parameter_value(mi, 'UsaOxigeno', float(usa_oxi))
    eal.save_loaded_asset(mi)
    instancias[nombre] = mi
log('materiales listos')


# -------------------------------------------------------------------- nivel
nivel = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actores = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if eal.does_asset_exist('/Game/Mapas/Respiracion'):
    nivel.load_level('/Game/Mapas/Respiracion')
    for a in actores.get_all_level_actors():
        actores.destroy_actor(a)
else:
    nivel.new_level('/Game/Mapas/Respiracion')

organos = {}
for nombre in ORGANOS:
    a = actores.spawn_actor_from_object(mallas[nombre], unreal.Vector(0, 0, 0))
    a.set_actor_label(nombre)
    # Cada organo trae varias partes (una por cada pieza original de Z-Anatomy);
    # todas llevan el mismo material, si no las que faltan se ven negras
    smc = a.static_mesh_component
    for i in range(smc.get_num_materials()):
        smc.set_material(i, instancias[nombre])
    # Uso la posicion que trae el FBX (cada pieza ya esta en su lugar anatomico)
    organos[nombre] = a

# Camara mirando hacia abajo, como el proyector sobre el maniqui.
# Arriba del cuadro = +X, izquierda = -Y: ahi queda la cabeza.
# Uso perspectiva desde 50 m con un angulo muy cerrado: se ve igual que una
# ortografica (sin deformacion) y evita los recortes de profundidad que tiene
# la camara ortografica en Unreal 5.5.
ANCHO = 80.0      # cm que cubre el ancho del cuadro
ALTURA = 5000.0   # cm entre la camara y los organos
cam = actores.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, ALTURA),
                                     unreal.Rotator(roll=0, pitch=-90, yaw=0))
cam.set_actor_label('Camara_Proyector')
cc = cam.camera_component
cc.set_editor_property('projection_mode', unreal.CameraProjectionMode.PERSPECTIVE)
cc.set_editor_property('field_of_view', math.degrees(2 * math.atan(ANCHO / 2 / ALTURA)))
cc.set_editor_property('aspect_ratio', 16.0 / 9.0)
cc.set_editor_property('constrain_aspect_ratio', True)

# Post Process: exposicion manual y algo de bloom para que el brillo se vea suave
pp = actores.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
pp.set_actor_label('PostProcess')
pp.set_editor_property('unbound', True)
s = pp.get_editor_property('settings')
for prop, val in [
    ('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL),
    ('auto_exposure_bias', 0.0),
    ('auto_exposure_apply_physical_camera_exposure', False),
    ('bloom_intensity', 0.8),
    ('vignette_intensity', 0.0),
    ('motion_blur_amount', 0.0),
]:
    s.set_editor_property('override_' + prop, True)
    s.set_editor_property(prop, val)
pp.set_editor_property('settings', s)
nivel.save_current_level()
log('nivel listo')


# ---------------------------------------------------------------- secuencia
if eal.does_asset_exist('/Game/Secuencias/Respiracion'):
    eal.delete_asset('/Game/Secuencias/Respiracion')
seq = crear('Respiracion', '/Game/Secuencias', unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
seq.set_tick_resolution(unreal.FrameRate(FPS, 1))
FIN = DURACION * FPS
seq.set_playback_start(0)
seq.set_playback_end(FIN)


def cuadro(t):
    return unreal.FrameNumber(int(round(t * FPS)))


def nueva_seccion(track):
    sec = track.add_section()
    sec.set_range(0, FIN)
    return sec


# Camara activa durante toda la secuencia
b_cam = seq.add_possessable(cam)
cortes = seq.add_track(unreal.MovieSceneCameraCutTrack)
corte = nueva_seccion(cortes)
corte.set_camera_binding_id(seq.get_binding_id(b_cam))

# Narracion
pista_audio = seq.add_track(unreal.MovieSceneAudioTrack)
sec_audio = nueva_seccion(pista_audio)
sec_audio.set_sound(sonido)


# Respiracion: una curva de 0 (vacio) a 1 (lleno). En reposo un ciclo cada 5 s;
# en la escena 4 (inspiracion) y la 6 (espiracion) respiraciones lentas y profundas.
def respiracion(t):
    if 55 <= t < 80 or 105 <= t < 123:
        periodo, amp = 6.0, 1.0
    else:
        periodo, amp = 5.0, 0.35
    b = 0.5 - 0.5 * math.cos(2 * math.pi * t / periodo)
    # Al final todo regresa a reposo
    if t >= 123:
        b *= max(0.0, (125 - t) / 2)
    return b * amp


def canales_transform(actor):
    b = seq.add_possessable(actor)
    tr = b.add_track(unreal.MovieScene3DTransformTrack)
    sec = nueva_seccion(tr)
    ch = sec.get_all_channels()  # 0-2 posicion, 3-5 rotacion, 6-8 escala
    loc = actor.get_actor_location()
    for i, v in enumerate([loc.x, loc.y, loc.z, 0, 0, 0, 1, 1, 1]):
        ch[i].set_default(v)
    return ch, loc


paso = 0.25
tiempos = [i * paso for i in range(int(DURACION / paso) + 1)]

for nombre in ('Pulmon_Derecho', 'Pulmon_Izquierdo'):
    ch, _ = canales_transform(organos[nombre])
    for t in tiempos:
        e = 1.0 + 0.10 * respiracion(t)  # hasta 10 % mas grandes al inspirar
        for i in (6, 7, 8):
            ch[i].add_key(cuadro(t), e)

# El diafragma baja (hacia los pies, +Y) al inspirar y sube al espirar
ch, loc = canales_transform(organos['Diafragma'])
for t in tiempos:
    ch[1].add_key(cuadro(t), loc.y + 3.0 * respiracion(t))
    ch[8].add_key(cuadro(t), 1.0 - 0.15 * respiracion(t))  # se aplana un poco

# Brillo de cada grupo por escena: el que se explica se enciende y el resto queda tenue
#            vias  traquea pulmones diafragma
BRILLOS = [
    (0.35, 0.35, 0.35, 0.35),  # 1 El sistema respiratorio
    (1.60, 0.30, 0.20, 0.15),  # 2 Vias superiores
    (0.50, 1.60, 0.30, 0.15),  # 3 Traquea y bronquios
    (0.30, 0.60, 1.20, 1.40),  # 4 Inspiracion
    (0.20, 0.40, 1.50, 0.30),  # 5 Intercambio gaseoso
    (0.70, 0.80, 1.00, 1.00),  # 6 Espiracion
]
pista_mpc = seq.add_track(unreal.MovieSceneMaterialParameterCollectionTrack)
pista_mpc.set_editor_property('mpc', mpc)
sec_mpc = nueva_seccion(pista_mpc)

for j, c in enumerate(CANALES[:4]):
    claves = [(0.0, 0.0), (2.0, BRILLOS[0][j])]
    for k in range(1, 6):
        claves.append((ESCENAS[k] - 0.5, BRILLOS[k - 1][j]))
        claves.append((ESCENAS[k] + 1.0, BRILLOS[k][j]))
    claves += [(123.0, BRILLOS[5][j]), (125.0, 0.0)]
    # En la escena 3 la traquea late, como si pasaran bocanadas de aire
    if c == 'BrilloTraquea':
        claves = [x for x in claves if not (36.0 < x[0] < 54.5)]
        claves += [(36.0 + i * 0.5, 1.6 + (0.6 if i % 2 else -0.4)) for i in range(1, 37)]
        claves.sort()
    for t, v in claves:
        sec_mpc.add_scalar_parameter_key(c, cuadro(t), v)

# Intercambio gaseoso: los pulmones pasan de azul a rojo y regresan al espirar
for t, v in [(0, 0), (82, 0), (100, 1), (105, 1), (112, 0), (125, 0)]:
    sec_mpc.add_scalar_parameter_key('Oxigeno', cuadro(t), float(v))

eal.save_loaded_asset(seq)

# Al darle Play la secuencia arranca sola y se repite sin parar (para la demo en vivo)
lsa = actores.spawn_actor_from_class(unreal.LevelSequenceActor, unreal.Vector(0, 0, 0))
lsa.set_actor_label('Secuencia_Respiracion')
lsa.set_sequence(seq)
ps = lsa.get_editor_property('playback_settings')
ciclo = ps.get_editor_property('loop_count')
ciclo.set_editor_property('value', -1)
ps.set_editor_property('loop_count', ciclo)
for obj, prop in ((ps, 'auto_play'), (lsa, 'auto_play')):
    try:
        obj.set_editor_property(prop, True)
        break
    except Exception:
        pass
lsa.set_editor_property('playback_settings', ps)
nivel.save_current_level()
log('secuencia lista: /Game/Secuencias/Respiracion')

# Cierro el editor para que el proceso termine solo
unreal.SystemLibrary.quit_editor()
