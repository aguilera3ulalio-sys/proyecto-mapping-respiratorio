# Mapping 3D del sistema respiratorio

Proyecto final de **Sistemas Inmersivos** · Dania Celeste Castro Chavarria

Una animación del sistema respiratorio se proyecta sobre el torso de un maniquí acostado. Los pulmones se inflan y se desinflan, el diafragma sube y baja, y el aire entra y sale por la tráquea y los bronquios, mientras una narración explica cada etapa.

**Herramientas:** Unreal Engine 5.8 · OBS Studio · Audacity · Map Club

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
└── video/
    ├── sistema_respiratorio_mapping.mp4                 2:05 · 1920×1080 · 30 fps · cabeza a la izquierda
    ├── sistema_respiratorio_mapping_con_narracion.mp4   el mismo video con la narración
    └── calibracion.png                    silueta y cuadrícula para alinear en Map Club
```

Al terminar el proyecto se agregan:

- `video/sistema_respiratorio_unreal.mp4`: la grabación de OBS de la escena de Unreal.
- `unreal/MappingRespiratorio/`: el proyecto de Unreal (solo `Config/`, `Content/` y el archivo `.uproject`; las carpetas `Binaries`, `Intermediate`, `Saved` y `DerivedDataCache` no se suben).
- `fotos/`: fotos de la demostración.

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
