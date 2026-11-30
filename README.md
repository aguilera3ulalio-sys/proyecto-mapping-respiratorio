# Mapping 3D del sistema respiratorio

Proyecto final de **Sistemas Inmersivos** · Dania Celeste Castro Chavarria

Una animación del sistema respiratorio se proyecta sobre el torso de un maniquí acostado. Los pulmones se inflan y se desinflan, el diafragma sube y baja, y el aire entra y sale por la tráquea y los bronquios, mientras una narración explica cada etapa.

**Herramientas:** Unreal Engine 5.5 · OBS Studio · Audacity · Map Club

## Contenido

```
proyecto-mapping-respiratorio/
├── README.md                     este archivo
├── CREDITOS.md                   autores y licencias (modelos 3D, software)
├── .gitignore                    archivos que no se suben
├── docs/
│   ├── Reporte_Sistema_Respiratorio_Dania_Castro.pdf
│   ├── Reporte_Sistema_Respiratorio_Dania_Castro.docx
│   └── Guia_paso_a_paso.pdf      cómo construir todo, paso a paso
├── guion/
│   └── narracion.md              texto de la voz, por escena y con tiempos
├── audio/
│   ├── narracion.wav             narración completa, 2:05, 48 kHz
│   └── escenas/                  la narración separada por escena
├── animacion/
│   └── respiracion.html          animación en vivo para proyectar (Chrome)
├── modelos/                      órganos de Z-Anatomy listos para Unreal
│   ├── *.fbx                     pulmones, tráquea y bronquios, vías superiores, diafragma
│   ├── sistema_respiratorio.blend
│   ├── exportar_organos.py       script de Blender que los saca de Z-Anatomy
│   └── vista_previa.png
├── unreal/MappingRespiratorio/   proyecto de Unreal Engine 5.5
│   ├── MappingRespiratorio.uproject
│   ├── Config/  Content/         escena, materiales, secuencia y audio
│   └── Scripts/                  scripts que arman la escena y la renderizan
└── video/
    ├── sistema_respiratorio_unreal.mp4                  escena de Unreal con narración · 2:05 · 1920×1080 · 30 fps
    ├── sistema_respiratorio_mapping.mp4                 animación de respaldo · 2:05 · 1920×1080 · 30 fps
    ├── sistema_respiratorio_mapping_con_narracion.mp4   la misma animación con la narración
    └── calibracion.png                                  silueta y cuadrícula para alinear en Map Club
```

En todos los videos la cabeza del maniquí queda a la izquierda.

## Escena de Unreal

Los órganos están acostados como el maniquí (pecho hacia arriba) y la cámara los mira desde arriba, igual que el proyector. Un material emisivo los hace brillar sin luces, y una Level Sequence de 2:05 enciende cada grupo de órganos en su escena, infla los pulmones, baja el diafragma y cambia los pulmones de azul a rojo durante el intercambio gaseoso. Al darle Play la secuencia corre en ciclo con la narración.

Para rehacer todo desde cero (en macOS, con Unreal 5.5):

```bash
cd unreal/MappingRespiratorio/Scripts
./correr.sh crear_escena.py    # importa los modelos y arma la escena
./correr.sh renderizar.py      # renderiza los 3750 cuadros en Saved/Render
swift armar_video.swift ../Saved/Render - sin_audio.mp4
afconvert -f m4af -d aac -b 192000 ../../../audio/narracion.wav narracion.m4a
swift pegar_audio.swift sin_audio.mp4 narracion.m4a ../../../video/sistema_respiratorio_unreal.mp4
```

## Escenas

| # | Tiempo | Escena |
|---|---|---|
| 1 | 0:00 | El sistema respiratorio |
| 2 | 0:15 | Vías respiratorias superiores |
| 3 | 0:35 | Tráquea y bronquios |
| 4 | 0:55 | Inspiración |
| 5 | 1:20 | Intercambio gaseoso |
| 6 | 1:45 | Espiración |

## Usar la animación

Abre `animacion/respiracion.html` en Chrome y haz doble clic para pantalla completa. Teclas:

| Tecla | Acción |
|---|---|
| H | ayuda |
| Espacio | pausa |
| ← → | ±5 s |
| 1–6 | ir a una escena |
| R | orientación (cabeza a la izquierda, arriba, a la derecha) |
| F | espejo |
| L / C / G | etiquetas / títulos / cuadrícula de calibración |

Arrastra `audio/narracion.wav` sobre la ventana para que la animación corra sincronizada con la voz.

También acepta opciones en la dirección: `respiracion.html?orient=arriba&labels=0&captions=0`.

## Narración

`audio/narracion.wav` se generó con la voz Paulina (español de México) a partir de `guion/narracion.md`. Cada escena entra un segundo después de que empieza su parte de la animación, así que la voz y la imagen coinciden sin ajustes.
