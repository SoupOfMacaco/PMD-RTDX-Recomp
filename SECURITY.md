# Política de seguridad

*English: report security problems privately through the repository's Security tab, never in a public issue.*

## Informar de una vulnerabilidad

Informa de los problemas de seguridad en privado, no en una *issue* ni en un *pull request* públicos.

1. Ve a la pestaña **[Security](https://github.com/SoupOfMacaco/PMD-RTDX-Recomp/security)** del repositorio y elige **Report a vulnerability**. Eso abre un aviso privado que solo ven quien lo envía y quien mantiene el proyecto.
2. Si ese botón no está, abre una *issue* pública titulada «Security contact request», sin detalles, y se responderá con una vía privada.

Di cuál es el problema, dónde está (archivo y línea), cómo reproducirlo con datos inventados y qué podría hacer un atacante con él. Indica el commit que probaste.

> [!WARNING]
> **Nunca adjuntes archivos del juego, claves, firmware, partidas ni código generado del juego**, ni siquiera en privado. Un informe debe reproducirse sin ellos. Quita antes de los registros los nombres de tus carpetas y cualquier dato personal.

## Qué cuenta

Cualquier cosa que pueda dañar a quien lo usa o a su equipo, por ejemplo:

- código del runtime o de las herramientas que un archivo del juego, una partida guardada o un paquete de red manipulados puedan hacer fallar;
- una forma de que este repositorio o su integración continua acaben conteniendo datos del juego o secretos.

Esto cubre el código de este repositorio. Buena parte de él viene de [OpenSmash-Ultimate](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate): si el problema está también en su código, conviene avisarles por su propia [política de seguridad](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/security). Este port no publica instaladores ni mantiene servidores; las partes de red de la plataforma original siguen en el árbol pero no se usan ni se han probado aquí.

## Qué pasa después

Se responde en el aviso privado, se trabaja ahí en el arreglo y se te acredita cuando se publique, salvo que prefieras no figurar. Es un proyecto de una persona en su tiempo libre: da un margen razonable antes de hablar de ello en público.
