# PMD: Rescue Team DX — Recomp

[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

**Estado: experimental, pero ya jugable.** Se puede jugar la historia desde el principio: se han completado la primera mazmorra (Arboleda Chica) y se ha entrado en la segunda (Mina Onda Trueno) a 60 fotogramas por segundo. Quedan fallos visuales, que se van corrigiendo mazmorra a mazmorra según aparecen (ver [Fallos conocidos](#fallos-conocidos)). Este repositorio es un intento temprano de llevar *PMD: Rescue Team DX* a PC como programa nativo mediante recompilación estática, usando como base la plataforma de [OpenSmash-Ultimate](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate).

A 18 de diciembre de 2026: el juego arranca con sonido, pasa la selección de idioma, la intro, el título y el menú, deja crear una partida nueva, guarda y reanuda, y se juega dentro de las mazmorras. Arboleda Chica se ve como el original (arreglado el 18 de diciembre); en Mina Onda Trueno las rocas y plantas, que salían negras, también (mismo día). Más allá está sin comprobar. Solo se ha probado en un equipo (ver [Equipo de prueba](#equipo-de-prueba)).

*English: an early, experimental attempt at a native PC port of PMD: Rescue Team DX by static recompilation, built on the OpenSmash-Ultimate platform. It boots, plays the intro, starts a new game and reaches the first dungeon, at 60 frames a second, with shadows that still flicker now and then. Tested on one machine only.*

> [!IMPORTANT]
> **Este repositorio no contiene el juego.** No incluye archivos del juego, claves, firmware, partidas guardadas ni código generado a partir del juego, y nunca los incluirá. Necesitas tu propia copia, volcada de tu propia consola.

## Qué es

La recompilación estática traduce el código ARM64 del juego a C una sola vez, lo compila para x86-64 y lo enlaza con un *runtime* que hace el papel de la consola (sistema operativo, archivos, entrada, audio y gráficos). Es el mismo enfoque que usa OpenSmash-Ultimate; aquí se está adaptando su recompilador y su runtime a otro juego.

## De dónde viene

Todo el trabajo de base es de **[OpenSmash-Ultimate](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate)**: el recompilador (`tools/`), el runtime (`runtime/`) y el lanzador. Este repositorio parte de una copia de su rama `main` (commit `7930bdc`, 1 de diciembre de 2026) y la modifica. Su README original se conserva en [`README.OpenSmash.md`](README.OpenSmash.md), y su documentación en [`docs/`](docs/) describe la plataforma tal como es para el juego para el que fue creada.

Si buscas un port terminado y jugable hoy, es el suyo (de su juego), no este.

## Qué se ha comprobado hasta ahora

Con el juego en su versión 1.0.2 (motor Unity 2018.3 con IL2CPP):

| Prueba | Resultado |
| :--- | :--- |
| Leer el volcado y extraer el código (`main`, `sdk`, `subsdk0`) con `tools/nca.py` | Funciona |
| Traducir el código a C (`tools/recomp.py coverage`) | 187.566 de 187.623 funciones de `main` (99,97 %) |
| Tablas de salto resueltas | 2.122 de 2.122 |
| Generar el C de los tres módulos (`recomp.py all --generate-only`) | Funciona: 884 MB de C |
| Compilar y enlazar (326 archivos de C, 428 objetos) | Funciona: ejecutable de 197 MB |
| Aplicar la actualización 1.0.2 sobre los datos de la versión 1.0.0 (`tools/update.py`) | Funciona: 134.506 de 134.506 bloques verificados |
| Arrancar | Funciona: el juego inicia, monta sus datos y su partida guardada, suena y avanza sin detenerse; a 55-60 fotogramas por segundo, también en la primera mazmorra |
| Partida nueva | Funciona hasta la primera mazmorra: test de personalidad, elección de personaje y compañero, apodo (se acepta y se guarda), primera escena |
| Imagen | Se dibujan la selección de idioma, la intro en 3D, la pantalla de título, el menú principal, el test de personalidad, la elección de personaje y compañero, el teclado de apodos, la primera escena de la historia y la primera mazmorra (a 60 fotogramas por segundo; ver fallos conocidos). El resto del juego está sin comprobar. La primera vez que se abre, compila los programas de sombreado del juego antes de la primera pantalla (alrededor de un minuto; el título de la ventana dice cuántos faltan) |

## Equipo de prueba

Todo lo que este README da por comprobado, y todas las cifras de rendimiento, salen de un único equipo, un portátil:

| Componente | |
| :--- | :--- |
| Procesador | AMD Ryzen 7 7445HS (6 núcleos, 12 hilos) |
| Memoria | 16 GB |
| Gráfica usada | NVIDIA GeForce RTX 3050 Laptop GPU, 4 GB (controlador 32.0.16.2114), con Direct3D 11 |
| Gráfica integrada | AMD Radeon 740M (no usada por el port) |
| Disco | SSD NVMe |
| Pantalla | 1920×1080 a 144 Hz; el juego se dibuja a su resolución original, 1280×720 |
| Sistema | Windows 11 Pro de 64 bits (compilación 26300) |

En otro equipo, otra gráfica u otro sistema no se ha probado nada: lo que funcione o falle ahí es información útil (ver [CONTRIBUTING.md](CONTRIBUTING.md)).

## Fallos conocidos

- **Mazmorra:** las manchas rayadas falsas y el parpadeo del terreno están resueltos (18 de diciembre de 2026, ver «número de instancia» en los cambios): comprobado quieto y caminando en una sala de Arboleda Chica, 128 fotogramas seguidos idénticos al final de cada fotograma. Queda una mancha rayada pequeña en alguna roca, sin contrastar con el original.
- **Escaleras de la mazmorra:** comprobadas en Mina Onda Trueno el 18 de diciembre: se ven como en el original (hueco de piedra gris con peldaños).
- **Sin comprobar todavía:** el resto de mazmorras, las escenas de historia posteriores y los menús del pueblo. Mina Onda Trueno comprobada hasta el piso 3 (salas, pasillos, combate, objetos, minimapa) a 60 fotogramas por segundo con `render_scale = 2`.
- **Primer arranque:** además de la compilación inicial, una pausa de unos 20 s por un único programa.

## Qué falta

- **Gráficos:** el traductor de gráficos se escribió para otro juego y Unity usa caminos que aquel no ejercita. Están resueltos los que han ido apareciendo hasta la primera mazmorra (superficies multimuestra, recorte de la imagen presentada, vértice base, copias desde memoria, constantes de media precisión, «quads», varias instrucciones de shader); queda comprobar el resto del juego, pantalla por pantalla.
- **Comodidad:** pantalla completa y más resolución que la de la consola, una tecla para acelerar el juego, nombre propio para el ejecutable.
- **Generalizar:** separar lo específico de cada juego para que la plataforma sirva a otros.
- **Runtime:** siguen sin sustituir de forma nativa muchas funciones del sistema que el juego importa (decodificación de vídeo, teclado en pantalla, tienda). Se irán añadiendo cuando el juego las llame.
- **Instrucciones sin traducir:** quedan 6 en `main`, ninguna alcanzada todavía.

## Cambios respecto a OpenSmash-Ultimate

- `tools/recomp.py`: los parches del runtime ligados a direcciones o firmas del juego original (`HLE_WRAP`, `HLE_WRAP_EXPORT`) se omiten cuando el módulo no tiene esa función, en vez de detener la compilación.
- `tools/hooks.txt`: vaciado; sus entradas eran direcciones del juego original, que se conservan en `tools/hooks.ssbu.txt`.
- `tools/game_config.py`, `tools/regcache.py`: opción `GC_ROOTS`. Un juego con recolector de basura (IL2CPP) busca referencias en la pila y los registros del juego; con ella, cada función sincroniza todos los registros antes de cada llamada, para que ninguna referencia viva solo en una variable local del código recompilado.
- `tools/lift_simd.py`, `runtime/recomp.h`: instrucciones vectoriales `addhn`/`subhn` (y sus formas redondeadas), `sqadd`/`uqadd`/`sqsub`/`uqsub`, `sqxtn`/`uqxtn`/`sqxtun`, comprobadas con `tools/dev/difftest.py`.
- `runtime/gpu_shader.c`: instrucciones de shader `SHFL` y `FSWZADD` (derivadas de pantalla). El programa de vértices suma el vértice base del dibujo al índice con el que lee sus atributos: Direct3D no lo incluye en `SV_VertexID`, y Unity dibuja cada lote de un búfer compartido con un vértice base distinto.
- `runtime/gpu_d3d11.c`, `runtime/maxwell3d.h`: destinos de dibujo multimuestra (MSAA) a su tamaño en píxeles, y la copia 2D que los resuelve.
- `runtime/ipc_vi.c`, `runtime/gpu_d3d11.c`: el recorte que el juego indica en `QueueBuffer` (dibuja 1280×720 dentro de búferes de 1920×1080) se aplica al presentar.
- `runtime/gpu_d3d11.c`: copias 2D cuyo origen son píxeles en la memoria del juego (así rellena Unity las texturas que calcula en la CPU, como su tabla de corrección de color: sin ella, toda escena 3D salía negra). Un dibujo sobre un destino recién creado espera a que sus programas terminen de compilar, con un tope por fotograma (`SSBU_SHADER_WAIT`).
- `runtime/gpu_shader.c`: instrucciones `ICMP` y `FCMP` (comparar y elegir).
- `runtime/gpu_shader.c`: las constantes de media precisión (16 bits) de una instrucción se convierten al traducir. El compilador de HLSL evalúa `f16tof32` de una constante como 0, así que toda instrucción de media precisión con un valor inmediato (`HADD2`, `HMUL2`, `HFMA2`, `HSETP2`) operaba con ceros: la carta de la intro y del título salía negra. (Nota del 10 de diciembre: fuera del juego, el compilador convierte bien `f16tof32` de una constante; el arreglo funciona, pero esta explicación de la causa está sin confirmar.)
- `runtime/gpu_d3d11.c`: los programas que siguen compilándose al acabar un fotograma se terminan antes del siguiente, en todos los hilos a la vez, y un dibujo espera a los suyos (con un tope por fotograma). Unity pide sus programas al arrancar, antes de necesitarlos; compilándose al lado del juego no estaban listos al llegar su escena, y las figuras salían como su contorno negro. `SSBU_SHADER_WAIT` elige la política.
- `runtime/gpu_d3d11.c`: ayudas de depuración: `SSBU_HLSL_OVERRIDE=<carpeta>` compila un programa desde un `.hlsl` editado (para sacar valores intermedios por pantalla), `SSBU_CAPTURE_SURFACES=<ancho>x<alto>` y `SSBU_CAPTURE_SURFACES_FROM=<segundos>` limitan el volcado de superficies.
- `runtime/gpu_d3d11.c`, `runtime/gpu_shader.c`: la primitiva «quads» (dos triángulos por cuadrilátero) y las instrucciones `TXQ` (tamaño de una textura), `TLDS` sobre una textura multimuestra y `LEA`. Con ellas el juego hace su propia copia de la escena para el fondo desenfocado de algunas pantallas; sin ellas mostraba ruido.
- `runtime/gpu_queue.c`, `runtime/ipc_vi.c`: el primer envío de un fotograma espera a que el anterior haya terminado de dibujarse. Unity reutiliza por turnos la memoria de sus constantes y vértices; con la cola de GPU atrasada, un fotograma se dibujaba con los datos del siguiente (sombras y fondo que saltaban al mover la cámara). `SSBU_GPU_FRAME_SYNC=0` lo desactiva.
- `runtime/gpu_d3d11.c`: los flujos de vértices se guardan en la GPU por dirección y tamaño y se reutilizan entre dibujos y entre fotogramas mientras sus bytes no cambien. Unity dibuja cada malla varias veces por fotograma desde búferes de cientos de KB; antes cada dibujo volvía a subir el suyo: 182 MB por fotograma en la primera mazmorra (15 fotogramas por segundo), ahora unos 22 MB (60). `SSBU_STREAM_CACHE=0` lo desactiva.
- `runtime/kernel.c`: `GetThreadContext3` ya no escribe justo debajo del puntero de pila del hilo pausado (pisaba las variables locales de la función en curso en cada recolección de basura), sino mucho más abajo.
- `runtime/gpu_d3d11.c`, `runtime/maxwell3d.h`: el sesgo de profundidad de los polígonos (unidades, pendiente y tope), que no se pasaba a Direct3D. El juego lo usa al dibujar su mapa de sombras. (Corregido el 18 de diciembre: la pendiente se leía del registro 0x56B, que siempre vale 0; es el 0x55B, donde el juego pone −1 en las pasadas de sombra.)
- `runtime/gpu_d3d11.c`, `runtime/gpu_vk.c`: **el número de instancia que lee el programa de vértices ya no incluye la instancia base del dibujo**; la instancia base solo desplaza los flujos de vértices por instancia, como en la consola. Unity dibuja cada grupo de una tabla de instancias con la primera entrada del grupo como instancia base y suma ese número él mismo (`unity_BaseInstanceID`); contado dos veces, cada grupo menos el primero leía las transformaciones de otros objetos o más allá del final de la tabla. Era la causa de las manchas rayadas falsas de la mazmorra, de su parpadeo (los datos de fuera de la tabla cambian cada fotograma), de las paredes casi vacías de rocas y hojas y de que faltaran el minimapa y el contador de monedas. Medido: antes, de 3 a 5 fotogramas distintos por cada 50 al final de fotograma; después, ninguno en 128. En Vulkan el mismo cambio está sin probar.
- `runtime/gpu_d3d11.c`: una copia 2D a un destino por bloques más estrecho que un bloque (16 píxeles) crea la textura con el ancho del rectángulo copiado, no con el del registro, que viene redondeado a 16. Unity rellena así sus tablas pequeñas (8×5: el color de los objetos de una mazmorra según la luz que reciben); con 16 de ancho solo se escribía la mitad izquierda y toda cara iluminada leía negro: las rocas, plantas y hierba de Mina Onda Trueno salían negras. Comprobado en esa mazmorra con captura.
- `runtime/gpu_d3d11.c`: más ayudas: `DRAWLOG=<n>` (`SSBU_LIVE`) registra los dibujos del fotograma siguiente, `SSBU_CAPTURE_TEX_SIZE`, `SSBU_LOG_TINY_TARGETS`; el registro de dibujo muestra la superficie que hay en la dirección de una textura pequeña y sus bytes en memoria.
- `runtime/gpu_d3d11.c`: ayuda de depuración: con `SSBU_LIVE` y `QCAPTURE`, cada dibujo deja en `q<n>/fp.txt` una huella de lo que lee del juego (flujos, índices, constantes) y su estado; `SSBU_FP_FULL=<dibujo>,…` vuelca las constantes enteras de esos dibujos. Así se vio que los fotogramas distintos recibían órdenes idénticas.
- `runtime/gpu_queue.c`: cada envío a la GPU ha terminado de dibujarse cuando vuelve la llamada que lo hizo (`SSBU_GPU_FRAME_SYNC`, 3 por defecto). Unity dibuja en un hilo propio mientras su hilo principal prepara el fotograma siguiente; con el dibujo atrasado, un fotograma lento salía sin terreno.
- `runtime/gpu_d3d11.c`: una subida pequeña (constantes, flujos cortos) se reutiliza solo si los bytes del juego son iguales a la copia de lo subido (`SSBU_UPLOAD_REUSE`, 3 por defecto). Con la forma original (1), que además daba por buena la subida anterior «si nada escribió ahí en este envío», el terreno y las sombras de la mazmorra cambiaban de un fotograma a otro: medido sobre la profundidad de la escena al final de cada fotograma, con 3 es idéntica fotograma tras fotograma. La causa exacta de que las dos formas juntas fallen no se ha encontrado. (Nota del 18 de diciembre: aquella medida se tomó con un diálogo en pantalla y no era representativa; el cambio de un fotograma a otro venía del número de instancia, más abajo.)
- `runtime/gpu_d3d11.c`, `runtime/ipc_vi.c`: `SSBU_CAPTURE_AT_QUEUE` vuelca las superficies cuando el juego entrega un fotograma terminado (al presentar, el juego puede ir ya por la mitad del siguiente); `SSBU_CAPTURE_SURFACES` admite dos tamaños; `SSBU_REUSE_CHECK`, `SSBU_KEPT_CB`.
- `runtime/hle_offline.c`: el objeto del filtro de palabras recibe la tabla virtual del SDK; el juego lo destruye a través de ella y se cerraba al confirmar un apodo.
- `runtime/hle_offline.c`: el filtro de palabras de la consola (`nn::ngc::ProfanityFilter`) con la firma que usa este juego.
- `tools/dev/shader_op_overlaps.py`: comprueba que ningún patrón de instrucción de shader pisa a otro. `SSBU_GFX_LOG_TARGET=<ancho>x<alto>` registra los dibujos sobre un destino de ese tamaño.
- `tools/dev/draw_summary.py`: resumen de los dibujos de un fotograma; `SSBU_GFX_WINDOW_DRAWS=<n>` limita los dibujos sobre la ventana, para ver qué aporta cada uno.
- `runtime/hle_fs.c`: quince funciones de `nn::fs` (lectura con opciones, renombrar, borrar y vaciar carpetas, confirmar varios montajes), a través del diario de guardado.
- `runtime/ipc_vi.c`, `runtime/hle_env.c`: `SSBU_VI_SIZE` y `SSBU_HANDHELD`, para anunciar al juego otra pantalla (1280×720, modo portátil).
- `runtime/gpu_d3d11.c`: de un búfer de vértices guardado que cambió solo se suben los trozos de 4 KB distintos, no el búfer entero. El búfer dinámico de 1 MB de Unity se usa en una veintena de dibujos por fotograma, cada uno tras cambiar unos cientos de bytes: en una sala de Mina Onda Trueno P-3 eran 23 MB por fotograma y 44 fps; ahora 7 MB y 60,0 fps (medido con `SSBU_LOG_STATS`, pantalla completa, `render_scale = 2`). Ayuda nueva: `STREAMLOG=<n>` en el archivo de `SSBU_LIVE` escribe en el registro las subidas de vértices del siguiente fotograma.
- Ayudas nuevas para seguir la lógica del juego (código nativo sin nombres): `tools/dev/memscan.py` busca en la memoria del juego en marcha dónde se guarda un número que se ve en pantalla (pasadas `new`/`next`), y `WATCH=<dirección>` (`WATCHLEN=<bytes>`) en el archivo de `SSBU_LIVE`, con `SSBU_WATCH=1`, escribe en `run.out` cada escritura a esa dirección con el valor anterior, el nuevo y la cadena de funciones del juego que la hace.
- Comprobado con ellas el gasto de barriga, que parecía demasiado rápido: no es un fallo. Se guarda como entero de 200 unidades por punto; cada turno resta 30 (0,15 puntos) y el propio juego lo multiplica por 3,75 en el turno en que el líder intercambia sitio con un compañero.
- `runtime/gpu_d3d11.c`: caché de índices. Cada dibujo indexado volvía a subir sus índices salvo que fueran los del dibujo anterior; Unity dibuja cada malla en varias pasadas intercaladas con otras, así que eran ~7 MB por fotograma. Ahora cada búfer de índices se sube una vez a un búfer propio y se compara en envíos posteriores. Pueblo (570–590 dibujos): de 14,7 ms y 48 fps a 6,6 ms y 60,0 fps. `SSBU_INDEX_CACHE=0` lo desactiva.
- `runtime/gpu_d3d11.c`: una imagen dibujada solo se lee de vuelta a memoria (copias del juego con origen en ella) si se usó en este fotograma o en los dos anteriores. Tras pasar por el pueblo, en Arboleda Chica el juego copiaba un búfer desde donde antes hubo una imagen de 1024×512 y cada copia la leía de vuelta: 8 ms por fotograma, 42 fps, y encima sobre memoria que ya era otra cosa. Medido solo en arranque limpio (60,0 fps, 8 ms); falta repetirlo en una sesión larga que pase por el pueblo.
- `SSBU_LIVE`: `PRESS=<n>:SUP|SDOWN|SLEFT|SRIGHT` mueve el stick izquierdo (los menús del juego no responden a la cruceta).
- `runtime/gpu_d3d11.c`: una imagen dibujada hace tiempo en una dirección ya no se usa como textura si la cabecera de la textura describe otra cosa (otro tamaño o formato comprimido). Tras ocho horas de sesión el retrato de un personaje en un diálogo salía como el búfer blanco de contornos que alguna vez se dibujó en su dirección. Comprobado solo que no rompe nada en una sesión corta; el caso de sesión larga no se ha podido repetir todavía.
- **Pendiente:** tras muchas horas de sesión bajan los fps en el pueblo y en diálogos (41 y 17 fps en capturas del usuario, 25 ms de gráfica en el registro); recién abierto, el mismo sitio va a 60. El acceso directo activa ahora `SSBU_LOG_STATS` para tener los números del renderizador en `build\play.log` cuando vuelva a pasar.
- Rendimiento (18-dic, RTX 3050 portátil, pantalla completa 1080p): 60 fps en menús, escenas, pueblo y casi toda la mazmorra con `render_scale = 1.5` (Full HD exacto) o 2. El límite es el hilo de gráficos: cuando procesar un fotograma pasa de ~10–11 ms (salas con muchas rocas, ~1.300 dibujos) baja a 54–58. No es la gráfica (misma cifra a 1, 1.5 y 2), ni `low_latency`, ni `SSBU_VI_READY`, ni esperas del juego a la gráfica (`SSBU_NV_WAITLOG` no registra ninguna); en el perfil ningún hilo se satura (principal ~40 %, gráficos ~40–50 %), lo que apunta a que trabajan uno tras otro. Pendiente.
- Mandos de prueba nuevos en el archivo de `SSBU_LIVE`: `PROFILE=<n>` (perfil de 10 s) y `SCALE=<x>`. **Fallo conocido:** cambiar la escala con el juego en marcha deja la escena en negro (solo se ven interfaz y texto) hasta reiniciar.
- Comprobado jugando el 18-dic: Mina Onda Trueno completa (pisos 3 a 5 con el desplazamiento automático del botón L, combates, efectos, rescate de los Magnemite), noche y mañana en la base, buzón y plaza del pueblo.
- `runtime/hle_env.c`: `nn::oe::GetDefaultDisplayResolution` responde 1920×1080 (1280×720 en modo portátil). Medido el 18-dic: este juego no la llama y dibuja siempre a 1280×720, también en modo televisor y tras recibir los avisos de cambio de modo; la definición se sube con `render_scale` en `config\display.ini` (1.5 = 1920×1080 reales; 3 = 3840×2160 reducido a la pantalla).
- `tools/dev/il2cpp_names.py`, `tools/dev/status_threads.py`, `tools/dev/romfs_get.py`: nombres de métodos C# por dirección, pilas de hilos con nombres, y extracción de archivos de los datos del juego.
- `tools/update.py`: el camino exacto (base original más su actualización) ya no exige `data.arc`, un archivo propio del juego original.
- `runtime/host.c`: la comprobación de versión espera el `main` de este juego (1.0.2); los informes de fallo incluyen los registros del juego (`guest registers`).
- `runtime/hle_env.c`: siete funciones de `nn::oe` que usa el arranque de un juego de Unity.
- `runtime/kernel.c`: llamadas al sistema `SetThreadActivity` (0x32) y `GetThreadContext3` (0x33), con las que el recolector de basura de IL2CPP detiene los demás hilos y lee sus registros.
- `runtime/gpu_window.c`, `tools/cc.py`, `media/pmd-rtdx-recomp.ico`, `tools/dev/make_icon.py`: título de la ventana e icono propios (dibujado por el script; sin arte del juego).
- `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `NOTICE.md`, `.github/ISSUE_TEMPLATE/`: reescritos o ampliados para este port.
- `.github/workflows/`: solo queda la comprobación de que no entran datos del juego. Los demás flujos eran de la plataforma original (sus pruebas, su lanzador, sus publicaciones) y aquí fallaban o publicaban sus binarios.

## Objetivos

- Pantalla completa y sin bordes, y más resolución que la de la consola.
- Elegir el idioma del juego.
- Mando y teclado, como en OpenSmash.

## Licencia

Software libre bajo la **GNU General Public License, versión 3 o posterior** (GPL-3.0-or-later), la misma que OpenSmash-Ultimate. [`LICENSE`](LICENSE) contiene el texto; las partes de terceros conservan sus licencias, listadas en [`NOTICE.md`](NOTICE.md).

La licencia cubre el código de este proyecto. No da ningún derecho sobre el juego, sus archivos ni nada construido a partir de ellos. Los nombres del juego y sus marcas pertenecen a sus respectivos dueños; este proyecto no está afiliado a ellos ni a OpenSmash-Ultimate.

> [!WARNING]
> No publiques archivos del juego, claves, partidas guardadas ni código generado del juego en *issues* o *pull requests*.
