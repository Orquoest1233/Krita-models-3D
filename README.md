# Maniquí 3D para Krita

Plugin para **Krita** que añade un panel (docker) con un **maniquí 3D articulado** para usar como referencia de poses y proporciones. Lo posas con el ratón o con deslizadores y lo pasas al lienzo como capa de imagen.

Está escrito en Python puro, sin dependencias externas. Funciona con **PyQt5 y PyQt6**, así que sirve tanto en Krita 5.x como en versiones más nuevas.

<!-- Sustituye por tus capturas, por ejemplo subiéndolas a una carpeta /imagenes -->
## Panel del plugin
<img width="501" height="752" alt="image" src="https://github.com/user-attachments/assets/ab13ee4e-9322-42a6-a32a-ec1748f6ba3c" />


## Plugin dentro de Krita
<img width="1281" height="874" alt="image" src="https://github.com/user-attachments/assets/aba4f1c4-504a-4538-8685-b02d4fe6d3db" />

## Características

- **Tres modelos**: cuerpo completo, mano y pie.
- **Esqueleto articulado** con cinemática directa: pelvis, cintura, pecho, cuello, cabeza, brazos, piernas, etc.
- **Posado con el ratón**: arrastra las articulaciones (puntos blancos) directamente sobre la vista, o ajusta *Flexión (X)*, *Giro (Y)* y *Lateral (Z)* con deslizadores y cajas numéricas. Doble clic en un deslizador para restablecerlo.
- **Aros de giro** de colores para rotar cada articulación sobre sus ejes.
- **Simetría** izquierda/derecha opcional, además de la función **Espejo**.
- **Límites de articulación** activables, para que las poses sean anatómicamente razonables.
- **Poses predefinidas**: Reposo, Pose A, Pose T, Caminando, Corriendo, Sentado, Brazos arriba, Contrapposto, Mano en la cadera, Brazos tras la cabeza, Saludando, Mirando atrás, Brazos cruzados, Manos al frente, Agachada, Arrodillada, Zancada, Patada alta, Salto, Salto en estrella, Puñetazo y Estirándose.
- **Proporciones predefinidas**: Joven femenina, Joven masculino, Chibi 2, Macho bajito, Curvilínea, Adulto femenino y Chibi femenina.
- **Ajustes de cuerpo** con deslizadores: cabeza, torso, brazos, piernas, grosor, hombros, cintura, caderas, busto, glúteos, cuello, manos, pies, orejas, grado de *chibi*, etc.
- **Cámara**: vistas rápidas (Frente, Lado, Espalda, Arriba, 3/4), centrar, zoom, desplazamiento y perspectiva.
- **Guías visuales**: suelo con cuadrícula, sombra y líneas guía de volumen.
- **Deshacer / Rehacer** de los cambios de pose.
- **Guardar y cargar poses** en archivo.
- **Exportación al lienzo**:
  - *Insertar como capa nueva*
  - *Actualizar capa* (reemplaza la capa insertada con la pose actual)
  - *Copiar* al portapapeles
  - *PNG…* para guardar como imagen
  - Selector de **tamaño de capa** (porcentaje del lienzo)

## Requisitos

- [Krita](https://krita.org/) con soporte de scripts de Python (incluido en las versiones oficiales).
- No necesita instalar ninguna librería adicional.

## Instalación

1. Descarga este repositorio (**Code → Download ZIP**) o clónalo.
2. En Krita abre **Configuración → Administrar recursos → Abrir carpeta de recursos**.
3. Entra en la carpeta `pykrita` (si no existe, créala).
4. Copia dentro de `pykrita`:
   - la carpeta `maniqui3d/`
   - el archivo `maniqui3d.desktop`

   Debe quedar así:

   ```
   pykrita/
   ├── maniqui3d.desktop
   └── maniqui3d/
       ├── __init__.py
       ├── figuras/
       ├── nucleo/
       └── ui/
   ```
5. Reinicia Krita.
6. Ve a **Configuración → Configurar Krita → Administrador de scripts de Python** y activa **Maniquí 3D**.
7. Reinicia Krita otra vez.
8. Abre el panel desde **Configuración → Paneles → Maniquí 3D**.

## Uso rápido

1. Elige el **modelo** (cuerpo completo, mano o pie) en el desplegable superior.
2. En la pestaña **Pose**, elige una pose base o arrastra los puntos blancos sobre la vista previa.
3. Para afinar, selecciona una articulación en **Editar** y mueve sus deslizadores.
4. En la pestaña **Cuerpo**, cambia las proporciones o elige un tipo de cuerpo predefinido.
5. En la pestaña **Vista**, ajusta la cámara.
6. Usa los botones de vista (**Frente, Lado, Espalda, Arriba, 3/4**) para orientar el maniquí.
7. Pulsa **Insertar como capa nueva** para llevarlo al lienzo. Si cambias la pose, usa **Actualizar capa**.

### Controles de la vista

| Botón | Función |
|-------|---------|
| Puntos | Muestra u oculta las articulaciones |
| Aros | Muestra u oculta los aros de giro |
| Guías | Muestra u oculta las líneas guía de volumen |
| Límites | Activa o desactiva los límites de articulación |
| Simetría | Copia en espejo los cambios al lado opuesto |

## Estructura del proyecto

```
maniqui3d/
├── __init__.py        # Registra el docker en Krita
├── figuras/           # Modelos (cuerpo, mano, pie), datos, poses y proporciones (sin Qt)
├── nucleo/            # Álgebra 3D, cámara, proyección y escena 2D (sin Qt)
└── ui/                # Interfaz Qt/Krita: docker, vista, widgets y compatibilidad PyQt5/6
```

La lógica (matemáticas, esqueleto, escena) está separada de la interfaz, así que el núcleo se puede probar o reutilizar fuera de Krita.

## Problemas conocidos / notas

- Si el plugin no aparece, comprueba que está activado en el *Administrador de scripts de Python* y que `maniqui3d.desktop` está junto a la carpeta `maniqui3d/`, no dentro.
- Si falla al arrancar, revisa **Configuración → Mostrar registro de depuración de Krita** (o `Ayuda → Mostrar registro de depuración`).

## Contribuir

¡Las sugerencias y los *pull requests* son bienvenidos! Abre un *issue* para reportar errores o proponer poses, proporciones o mejoras.

## Licencia

<!-- Elige una licencia (MIT, GPL-3.0...) y añade el archivo LICENSE -->
Pendiente de definir. Añade aquí la licencia de tu proyecto.

## Autor

Creado por **[tu nombre / usuario de GitHub]**.



