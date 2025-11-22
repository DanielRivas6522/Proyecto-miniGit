# MiniGit (versión reducida)

Implementación mínima de control de versiones por archivos usando solo el sistema de ficheros.

Comandos básicos (PowerShell):

- Inicializar repositorio:
  `python .\minigit.py init`
- Añadir archivo al área de preparación:
  `python .\minigit.py add archivo.txt`
- Crear commit con mensaje:
  `python .\minigit.py commit "mensaje"`
- Restaurar archivos desde un commit (ID corto):
  `python .\minigit.py restore <id>`

- Ver estado (staging y commits legibles):
  `python .\minigit.py status`

Nota sobre objetos:
- Los archivos en `.minigit\objects\` se guardan con formato `basename__hash` para identificarlos más fácilmente.

Notas:
- Los objetos se guardan en `.minigit/objects/` y los commits en `.minigit/commits/`.
- El área de preparación es `.minigit/index.json`.

1) Inicializar el repositorio
  - Comando: `python .\minigit.py init`
  - Comprueba que existen las carpetas: `.minigit\commits`, `.minigit\objects` y el fichero `.minigit\index.json`.

2) Crear un archivo de ejemplo
  - Crea `archivo.txt` con contenido cualquiera (por ejemplo, con el Bloc de notas o PowerShell):
    `Set-Content -Path archivo.txt -Value "Texto de ejemplo" -Encoding UTF8`

  - Si el archivo está fuera de la carpeta del proyecto (opciones):
    a) Recomendado — copiar dentro del proyecto y luego añadir:
       `Copy-Item "C:\Ruta\al\archivo.txt" .\`
       `python .\minigit.py add archivo.txt`
    b) Alternativa — añadir con ruta absoluta (se guardará la ruta original):
       `python .\minigit.py add "C:\Ruta\al\archivo.txt"`
       Nota: al `restore` se intentará escribir en la misma ruta absoluta, puede requerir permisos.

3) Añadir al área de preparación (staging)
  - Comando: `python .\minigit.py add archivo.txt`
  - Verifica `index.json` con: `Get-Content .\.minigit\index.json -Raw`

4) Hacer un commit
  - Comando: `python .\minigit.py commit "mensaje del commit"`
  - Se creará `.minigit\commits\<id>.json` y en `.minigit\objects\` aparecerá el objeto `archivo.txt__<hash>`.

5) Comprobar estado y contenido interno
  - `python .\minigit.py status` — muestra staging (index) y lista de commits con sus archivos.
  - Para ver un commit en crudo:
    `Get-Content .\.minigit\commits\<id>.json -Raw`
  - Para ver el objeto guardado:
    `Get-Content .\.minigit\objects\archivo.txt__<hash> -Raw`

6) Restaurar un commit (simular recuperación)
  - Borra o renombra `archivo.txt` y ejecuta:
    `python .\minigit.py restore <id>`
  - El archivo se restaurará desde `.minigit\objects\archivo.txt__<hash>`.

Orden recomendado para el flujo práctico
- 1) `python .\minigit.py init`
- 2) Copiar el archivo al proyecto (si está fuera): `Copy-Item ...` (opcional)
- 3) `python .\minigit.py add <ruta_o_nombre>`
- 4) `python .\minigit.py commit "mensaje"`
- 5) `python .\minigit.py status` (ver commits y mapeos)
- 6) (Opcional) borrar el archivo y `python .\minigit.py restore <id>` para verificar restauración


