# Mejora continua

El sistema aprende de cada corrección del profesor. Nada de lo que diga se pierde al cerrar el chat: queda en archivos que la próxima sesión lee al empezar.

## Qué archivo guarda qué

| Archivo | Contenido | Alcance |
|---|---|---|
| `evaluaciones/<eval>/decisiones.md` | Reglas de corrección de esa prueba ("en P2.3, olvidar el signo vale 3 de 6") | Una evaluación |
| `aprendizajes/lecciones.md` | Reglas y preferencias que valen para pruebas futuras | Todas las sesiones |
| `aprendizajes/registro.jsonl` | Cada cambio de puntaje hecho por el profesor, con el antes y el después | Histórico, lo escribe el script |
| `aprendizajes/metricas.md` | Concordancia modelo-profesor por evaluación | Lo genera el script |
| `aprendizajes/historial.md` | Retrospectiva breve al cerrar cada evaluación | Histórico |

## Si el profesor revisó en el revisor web

El revisor (`python scripts/revisor.py`) guarda cada cambio y cada aprobación por su cuenta, pero no escribe decisiones ni lecciones: eso es trabajo tuyo. Cuando el profesor diga que terminó de revisar, o al retomar una evaluación:

1. Lee las entradas nuevas de `aprendizajes/registro.jsonl` de esa evaluación (cada una trae puntaje del modelo, puntaje del profesor, motivo y categoría; las que tienen el mismo puntaje son confirmaciones de una duda).
2. Para cada cambio, sigue los pasos 2 a 6 de "Procedimiento ante una corrección".
3. Las confirmaciones sin cambio también enseñan: si un tipo de duda se confirma siempre, es una marca innecesaria; anótalo como lección para dejar de marcarlo.

## Cuándo se activa

Siempre que el profesor:

- cambie un puntaje ("aquí eran 5, no 3"),
- corrija una lectura ("eso es un 7, no un 1"),
- dé un criterio ("a los que olvidan la constante no les descuentes"),
- exprese una preferencia de formato o de trato ("las justificaciones más cortas"),
- o señale un error del procedimiento.

No hace falta que lo pida. Hazlo y avisa en una línea qué guardaste y dónde.

## Procedimiento ante una corrección

1. **Registrar.** Si cambia un puntaje:
   ```
   python scripts/corregir.py corregir-humano <eval> <alumno> <criterio> <puntaje> --motivo "<razón del profesor>" --categoria <cat> [--estaba-marcado]
   ```
   Usa `--estaba-marcado` si ese criterio estaba en la cola de revisión. Categorías:
   - `lectura`: el modelo leyó mal la hoja.
   - `criterio`: leyó bien pero aplicó la pauta distinto al profesor.
   - `pauta`: la pauta estaba mal estructurada, incompleta o errónea.
   - `matematica`: el modelo verificó mal un cálculo o una equivalencia.
   - `omision`: no vio trabajo que estaba en la hoja (otra página, margen, reverso).
   - `otro`.
2. **Entender la causa.** Vuelve a la foto y determina por qué fallaste. Si no entiendes la razón del profesor, pregunta una vez: una lección mal entendida hace daño.
3. **Decisión de la evaluación.** Si la regla aplica a otros alumnos, agrégala a `decisiones.md` con el formato de la plantilla. Si implica un puntaje nuevo, agrégalo como nivel en `pauta.json`.
4. **Propagar.** Revisa a todos los alumnos ya corregidos en ese criterio (`consistencia <eval> --criterio <id>`), aplica la regla y recalcula. Informa cuántos cambiaron y cuáles. Estos cambios los hace el modelo en `puntaje`, no con `corregir-humano`.
5. **Lección general.** Si serviría en otra prueba, agrégala a `aprendizajes/lecciones.md`. Criterio para decidir: ¿un corrector nuevo cometería el mismo error en otra prueba de este profesor? Si sí, es lección.
6. **Avisar.** Una línea: `Guardado: decisión D-004 en esta prueba y lección L-012 (signos en cofactores). Recalculé 3 alumnos.`

## Cómo escribir una lección

Formato en `aprendizajes/lecciones.md`. Una lección buena es:

- **Accionable:** dice qué hacer distinto, no qué salió mal. "Antes de descontar por un signo en un cofactor, leer el recorte de esa fila" sirve; "tener más cuidado con los signos" no.
- **Con su porqué:** el motivo permite aplicarla bien a casos nuevos.
- **Con alcance:** `general`, una asignatura, o una preferencia del profesor.
- **Con origen:** evaluación y fecha, para poder revisarla después.

Mantén el archivo corto (meta: menos de 80 lecciones). Antes de agregar, busca si ya existe una parecida y refínala. Si una lección nueva contradice una anterior, pregunta al profesor cuál vale y mueve la otra a la sección "Retiradas" con fecha y motivo.

Las preferencias del profesor (tono de los comentarios, política de arrastre, formato de entrega) van en la sección "Preferencias del profesor" y se aplican sin preguntar en las siguientes evaluaciones.

## Cierre de una evaluación

Cuando el profesor termina de revisar:

1. `python scripts/corregir.py aprobar <eval> --todos` (o por alumno, si revisó solo algunos: las métricas cuentan solo lo revisado).
2. `python scripts/corregir.py metricas`.
3. Agrega una entrada a `aprendizajes/historial.md`:
   - evaluación, fecha, alumnos;
   - acuerdo, error total medio y sorpresas (de `metricas.md`), y cómo se comparan con la evaluación anterior;
   - los dos o tres errores más repetidos del modelo y su causa;
   - lecciones agregadas o retiradas;
   - una propuesta concreta de mejora del sistema, si la hay.
4. Cuéntale al profesor el resumen en cuatro líneas.

## Cómo leer las métricas

- **Acuerdo %:** criterios donde el profesor mantuvo el puntaje del modelo. Debe subir.
- **Error total medio:** puntos de diferencia por alumno entre el modelo y la nota final. Debe bajar.
- **Sorpresas:** cambios del profesor en criterios que el modelo no había marcado para revisar. Es el indicador clave: un error marcado es un sistema que funciona; un error no marcado es uno que habría pasado sin que nadie lo viera. Debe tender a cero.
- **Tasa de cambio según la confianza:** si los criterios con confianza "alta" se cambian casi tanto como los de "media", la confianza declarada no sirve para decidir qué revisar y hay que apoyarse en las marcas y en la muestra de auditoría.
- **Criterios más corregidos:** son los que conviene reescribir en la próxima pauta o dotar de niveles, en vez de corregir puntaje por puntaje.
- **Categorías:** dicen dónde mejorar. Mucha `lectura`: pedir mejores fotos y usar más recortes. Mucho `criterio`: falta calibración o niveles en la pauta. Mucha `pauta`: dedicar más tiempo a estructurarla y confirmarla.

Si una categoría domina dos evaluaciones seguidas, propón al profesor un cambio en las guías y, si lo aprueba, edita el archivo de `guidelines/` correspondiente y anótalo en `historial.md`.

## Límites

- Las lecciones ajustan criterios y cuidados; no autorizan a saltarse las reglas de `AGENTS.md`.
- No guardes en `lecciones.md` nombres de alumnos ni contenido de sus respuestas: solo la regla.
- No edites `registro.jsonl` a mano.
