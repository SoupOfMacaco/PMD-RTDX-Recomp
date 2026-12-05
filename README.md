# PMD: Rescue Team DX — Recomp

[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

**Estado: experimental. Todavía no arranca.** Este repositorio es un intento temprano de llevar *PMD: Rescue Team DX* a PC como programa nativo mediante recompilación estática, usando como base la plataforma de [OpenSmash-Ultimate](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate).

*English: an early, experimental attempt at a native PC port of PMD: Rescue Team DX by static recompilation, built on the OpenSmash-Ultimate platform. It does not boot yet.*

> [!IMPORTANT]
> **Este repositorio no contiene el juego.** No incluye archivos del juego, claves, firmware, partidas guardadas ni código generado a partir del juego, y nunca los incluirá. Necesitas tu propia copia, volcada de tu propia consola.

## Qué es

La recompilación estática traduce el código ARM64 del juego a C una sola vez, lo compila para x86-64 y lo enlaza con un *runtime* que hace el papel de la consola (sistema operativo, archivos, entrada, audio y gráficos). Es el mismo enfoque que usa OpenSmash-Ultimate; aquí se está adaptando su recompilador y su runtime a otro juego.

## De dónde viene

Todo el trabajo de base es de **[OpenSmash-Ultimate](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate)**: el recompilador (`tools/`), el runtime (`runtime/`) y el lanzador. Este repositorio parte de una copia de su rama `main` (commit `7930bdc`, 1 de diciembre de 2026) y la modifica. Su README original se conserva en [`README.OpenSmash.md`](README.OpenSmash.md), y su documentación en [`docs/`](docs/) describe la plataforma tal como es para el juego para el que fue creada.

Si buscas un port que funcione hoy, es el suyo, no este.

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
| Arrancar | Entra en `nnMain`, monta los datos, crea la ventana, abre el audio, elige la tarjeta gráfica y el idioma, y arranca 28 hilos del juego. Se detiene durante la inicialización de Unity, antes de dibujar: una referencia nula en código C# del juego, todavía sin diagnosticar |

## Qué falta

- **Instrucciones sin traducir:** unas pocas operaciones vectoriales (`addhn`, `uqadd`, `sqxtn` y parecidas) que el recompilador aún no conoce.
- **Runtime:** el de OpenSmash está especializado en su juego. De las 908 funciones del sistema que usa este, sustituye de forma nativa 182. Faltan, sobre todo, audio, decodificación de vídeo y partes del sistema operativo.
- **Gráficos:** es la mayor incógnita. Este juego dibuja a través de Unity, de forma distinta al juego para el que se escribió el traductor de gráficos.

## Cambios respecto a OpenSmash-Ultimate

- `tools/recomp.py`: los parches del runtime ligados a direcciones o firmas del juego original (`HLE_WRAP`, `HLE_WRAP_EXPORT`) se omiten cuando el módulo no tiene esa función, en vez de detener la compilación.
- `tools/hooks.txt`: vaciado; sus entradas eran direcciones del juego original, que se conservan en `tools/hooks.ssbu.txt`.
- `tools/update.py`: el camino exacto (base original más su actualización) ya no exige `data.arc`, un archivo propio del juego original.
- `runtime/host.c`: la comprobación de versión espera el `main` de este juego (1.0.2); los informes de fallo incluyen los registros del juego (`guest registers`).
- `runtime/hle_env.c`: siete funciones de `nn::oe` que usa el arranque de un juego de Unity.
- `runtime/kernel.c`: llamadas al sistema `SetThreadActivity` (0x32) y `GetThreadContext3` (0x33), con las que el recolector de basura de IL2CPP detiene los demás hilos y lee sus registros.
- `runtime/gpu_window.c`, `tools/cc.py`, `media/pmd-rtdx-recomp.ico`, `tools/dev/make_icon.py`: título de la ventana e icono propios (dibujado por el script; sin arte del juego).
- `README.md`: este archivo.

## Objetivos

- Pantalla completa y sin bordes, y más resolución que la de la consola.
- Elegir el idioma del juego.
- Mando y teclado, como en OpenSmash.

## Licencia

Software libre bajo la **GNU General Public License, versión 3 o posterior** (GPL-3.0-or-later), la misma que OpenSmash-Ultimate. [`LICENSE`](LICENSE) contiene el texto; las partes de terceros conservan sus licencias, listadas en [`NOTICE.md`](NOTICE.md).

La licencia cubre el código de este proyecto. No da ningún derecho sobre el juego, sus archivos ni nada construido a partir de ellos. Los nombres del juego y sus marcas pertenecen a sus respectivos dueños; este proyecto no está afiliado a ellos ni a OpenSmash-Ultimate.

> [!WARNING]
> No publiques archivos del juego, claves, partidas guardadas ni código generado del juego en *issues* o *pull requests*.
