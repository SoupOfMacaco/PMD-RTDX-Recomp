# Contribuir

Gracias por querer ayudar. **PMD: Rescue Team DX — Recomp** es un intento experimental de llevar *PMD: Rescue Team DX* a PC como programa nativo por recompilación estática. Parte de una copia de [OpenSmash-Ultimate](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate) (su recompilador en `tools/`, su runtime en `runtime/`) y la adapta a otro juego, hecho con Unity e IL2CPP. El [README](README.md) dice qué funciona hoy y qué no.

*English: contributions are welcome in Spanish or English. The three rules below are the same as upstream's and are not negotiable.*

Es un proyecto pequeño y temprano: arranca, pasa la intro y llega a la primera mazmorra, pero va lento ahí y tiene fallos conocidos. Lo que se arregla aquí en el recompilador o el runtime y sirva a la plataforma original se puede proponer también allí.

Lee las tres reglas antes que nada. No son preferencias de estilo: una contribución que rompa una no se puede aceptar, por bueno que sea el código.

## Las tres reglas

### 1. Nada derivado del juego entra en el repositorio

Ni código del juego, ni funciones traducidas o descompiladas, ni recursos, ni binarios de shaders, ni partidas guardadas, ni claves, ni firmware. Todo eso se genera en el PC de cada persona a partir de su propia copia y se queda ahí: las carpetas `dump/`, `build/`, `save/` y `reports/` están en `.gitignore`. La comprobación automática de cada *push* (`.github/workflows/no-game-data.yml`) falla ante tipos de archivo de la consola, archivos de claves y cualquier archivo de más de 10 MB.

En la práctica:

- Las herramientas pueden *leer* los archivos del juego y contener nombres (de funciones, de métodos de C#, rutas internas) y direcciones. No pueden contener el contenido al que apuntan: ni instrucciones, ni tablas de datos, ni capturas de memoria.
- Un arreglo para una función del juego se expresa como una regla en una herramienta o como una sustitución en el runtime, no como una copia pegada de la función.
- Las capturas de pantalla y los vídeos del port en marcha están bien en las *issues*. Los volcados, los archivos extraídos y el código generado no: ni adjuntos ni enlazados.
- No pidas, ofrezcas ni enlaces copias del juego, claves o firmware en ningún sitio de este proyecto.

### 2. Solo fuentes limpias

Trabaja únicamente a partir de: tu propia copia del juego obtenida legalmente, documentación y cabeceras públicas, y proyectos de código abierto bajo sus licencias (acreditados en [NOTICE.md](NOTICE.md)). Nada de material filtrado o confidencial: en particular, ni el SDK propietario de la consola, ni sus cabeceras, ni su documentación, ni notas derivadas de ellos. Si has visto ese material para la parte en la que quieres trabajar, trabaja en otra.

Si traes una técnica o código de otro proyecto de código abierto, di cuál en el *pull request* y respeta su licencia.

### 3. Toda afirmación está medida

El README dice qué se probó y qué no. Que siga así:

- «Funciona» significa que lo ejecutaste y puedes decir cómo: qué GPU, qué sistema, qué pantalla del juego, cuánto tiempo.
- «Igual que el original» significa que una comparación lo dijo (contra una captura de referencia o contra el emulador de instrucciones), no que parecía correcto.
- «Más rápido» significa que lo mediste antes y después, en un equipo que nombras.
- Di lo que no verificaste. Un *pull request* que enumera sus huecos se acepta antes que uno que lo afirma todo.
- Si algo documentado como funcional no lo es, abre una *issue*. Eso es una contribución.

## Uso de IA

Este port se ha escrito en gran parte con un agente de IA (casi todos los commits nombran a Claude como coautor), igual que el proyecto del que parte. Las contribuciones asistidas por IA son bienvenidas en los mismos términos que cualquier otra: entiendes lo que envías, lo ejecutaste y se cumplen las tres reglas. Una respuesta de IA sin verificar sobre cómo funciona el juego o la consola no es una prueba; un test sí.

## Formas de ayudar

- **Probar en tu equipo.** Otras GPU (sobre todo AMD e integradas), otros mandos, otras versiones de Windows. Indica GPU y versión del controlador, y adjunta el registro.
- **Avanzar en el juego.** Casi todo más allá de la primera mazmorra está sin comprobar. Un informe «pantalla X: pasó esto, registro adjunto», con una captura de cómo debería verse, es muy útil.
- **Rendimiento.** La primera mazmorra va a unos 11 fotogramas por segundo; cualquier medición que diga dónde se va el tiempo ayuda.
- **Gráficos.** El traductor de gráficos se escribió para otro juego y Unity usa caminos que aquel no ejercita: instrucciones de shader, formatos y primitivas que falten.
- **Funciones del sistema.** Las que el juego importa y aún no tienen sustituto nativo (vídeo, tienda y otras) se añaden cuando el juego las llama.
- **Generalizar.** Separar lo específico de un juego de la plataforma, para que sirva a otros.

## Compilar

Necesitas tu propia copia del juego en su versión 1.0.2 (la base 1.0.0 más su actualización) y tus claves. Las herramientas son las de la plataforma original, cuya guía sigue siendo la referencia para preparar el entorno: [`docs/BUILDING.md`](docs/BUILDING.md) (escrita para su juego; las rutas y versiones del juego cambian). Con el código extraído en `dump/exefs`:

```
python tools/recomp.py all dump/exefs --out build --jobs 10
build/ssbu.exe dump/modules
```

La compilación genera varios gigabytes de archivos que git ignora. El ejecutable conserva por ahora el nombre `ssbu.exe` de la plataforma original, y las variables de entorno su prefijo `SSBU_`.

## Probar

Las pruebas que arrancan el juego deben ir por guion, no jugadas a mano. El runtime pulsa botones según un horario (`SSBU_INPUT="20:A,24:A"`), guarda fotogramas (`SSBU_CAPTURE`, `SSBU_CAPTURE_EVERY`, `SSBU_CAPTURE_AFTER`), vuelca las superficies intermedias (`SSBU_CAPTURE_SURFACES`) y registra los dibujos de un fotograma (`SSBU_GFX_DEBUG=16` con `SSBU_GFX_LOG_AT`, o `SSBU_GFX_LOG_PS`). La lista de cambios del README nombra cada opción añadida aquí; [`docs/TESTING-RUNS.md`](docs/TESTING-RUNS.md) describe las de la plataforma original.

Dos comprobaciones cargan con casi todo el peso:

- **Cambios en el traductor de instrucciones** (`tools/lift*.py`): la prueba diferencial contra el emulador Unicorn, `tools/dev/difftest.py`. Una instrucción cuenta como correcta cuando se comparó, no cuando compila.
- **Cambios en gráficos:** una captura de la misma pantalla antes y después, comparada con una de referencia del juego original, y `tools/dev/shader_op_overlaps.py` si tocaste la tabla de instrucciones de shader. Si puede costar tiempo, fotogramas por segundo antes y después.

Di en el *pull request* cuáles ejecutaste.

## Informar de un problema

Incluye:

- qué hiciste, paso a paso, y qué esperabas;
- sistema operativo, GPU y versión del controlador;
- el registro de la ejecución (`build/play.log`) y, tras un cierre o un bloqueo, el informe que el runtime escribió en `reports/`;
- si pasa siempre.

Antes de adjuntar un registro, comprueba que no contiene nada personal (nombres de usuario en rutas, por ejemplo). Nunca adjuntes archivos del juego, claves, partidas ni código generado. Los problemas de seguridad van por [SECURITY.md](SECURITY.md), no por una *issue* pública.

## Código

- **Lenguajes.** El runtime es C (dialecto GNU de clang); las herramientas, Python 3.10 o posterior. Sin dependencias nuevas sin hablarlo antes.
- **Estilo.** Imita el archivo que editas: sus nombres, su densidad de comentarios, su disposición. Los comentarios explican el *porqué* y lo que se midió. Los cambios propios de este port van marcados con «PMD port» donde se apartan del original.
- **Interruptores.** Lo experimental o de prueba va detrás de una variable de entorno, con una línea de documentación.
- **Conocimiento específico del juego** (una dirección, una disposición de datos) se escribe con cómo se obtuvo: visto en el binario, tomado de una fuente pública o inferido. Una inferencia se marca como tal.
- **Sin falsos silenciosos.** Si una función del sistema se responde con una simplificación, dilo donde se implementa.
- **Un cambio por *pull request***, con qué hace, cómo se probó y qué no se probó.

## Commits y licencia

- Mensajes que digan qué cambió y por qué, y qué prueba se hizo.
- Al contribuir aceptas que tu contribución queda bajo la licencia del proyecto, la GNU General Public License versión 3 o posterior (GPL-3.0-or-later, ver [`LICENSE`](LICENSE)), la misma que OpenSmash-Ultimate, y que tienes derecho a aportarla.
- Sin datos personales en los commits: ni rutas locales con nombres de usuario ni correos en código, documentos o registros.

## Trato

Sé directo y amable. Discute la idea, no a la persona. El acoso y todo lo que ponga el proyecto en riesgo legal (peticiones de archivos del juego, enlaces a ellos) se elimina.

## Legal

Este proyecto no está afiliado a Nintendo, The Pokémon Company, Spike Chunsoft ni a OpenSmash-Ultimate. No contiene código ni recursos del juego y no ayuda a nadie a obtenerlos. Si dudas de si algo que quieres aportar es aceptable, pregunta en una *issue* antes de enviarlo.
