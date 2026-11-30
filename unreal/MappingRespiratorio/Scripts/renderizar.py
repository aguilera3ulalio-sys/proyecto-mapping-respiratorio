# Renderiza la secuencia completa (2:05 a 30 fps, 1920x1080) como imagenes JPG (PNG no cabe en el disco)
# con Movie Render Queue. Despues se juntan con la narracion en un MP4.
#
# Se corre con el editor abierto:
#   UnrealEditor MappingRespiratorio.uproject -ExecCmds="py Scripts/renderizar.py"
# (no con -ExecutePythonScript: en 5.5 ese cierra el editor antes de que acabe el render)
import os
import unreal

SALIDA = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Saved', 'Render'))

subsistema = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
cola = subsistema.get_queue()
for j in list(cola.get_jobs()):
    cola.delete_job(j)

job = cola.allocate_new_job(unreal.MoviePipelineExecutorJob)
job.sequence = unreal.SoftObjectPath('/Game/Secuencias/Respiracion.Respiracion')
job.map = unreal.SoftObjectPath('/Game/Mapas/Respiracion.Respiracion')
job.job_name = 'Respiracion'

cfg = job.get_configuration()
salida = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
salida.output_directory = unreal.DirectoryPath(SALIDA)
salida.file_name_format = 'cuadro_{frame_number}'
salida.output_resolution = unreal.IntPoint(1920, 1080)
salida.zero_pad_frame_numbers = 5
salida.use_custom_frame_rate = True
salida.output_frame_rate = unreal.FrameRate(30, 1)
# Para una prueba rapida: crear el archivo Scripts/PRUEBA y solo se renderiza
# un segundo a la mitad de la inspiracion (cuadros 1950 a 1980)
if os.path.exists(os.path.join(os.path.dirname(__file__), 'PRUEBA')):
    salida.use_custom_playback_range = True
    salida.custom_start_frame = 1950
    salida.custom_end_frame = 1980
    salida.output_directory = unreal.DirectoryPath(SALIDA + '_prueba')
cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_JPG)
# Un poco de antialiasing para que los bordes de los organos no se vean dentados
aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
aa.spatial_sample_count = 1
aa.temporal_sample_count = 4
aa.override_anti_aliasing = True
aa.anti_aliasing_method = unreal.AntiAliasingMethod.AAM_NONE


def al_terminar(executor, exito):
    unreal.log_warning('[Respiracion] render terminado, exito=%s' % exito)
    # Cierro el editor para que el proceso termine solo
    unreal.SystemLibrary.quit_editor()


# Si arranco el render en cuanto abre el editor, la ventana de juego se cierra
# sola; por eso espero unos cuadros del editor antes de empezar.
estado = {'cuadros': 0, 'gancho': None, 'ejecutor': None}


def esperar_y_renderizar(delta):
    estado['cuadros'] += 1
    if estado['cuadros'] < 300:
        return
    unreal.unregister_slate_post_tick_callback(estado['gancho'])
    unreal.log_warning('[Respiracion] empezando render')
    ej = subsistema.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    ej.on_executor_finished_delegate.add_callable_unique(al_terminar)
    estado['ejecutor'] = ej


estado['gancho'] = unreal.register_slate_post_tick_callback(esperar_y_renderizar)
