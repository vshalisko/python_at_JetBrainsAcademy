# Gestor de Tareas por Línea de Comandos (Task Manager)

Aplicación de gestión de tareas por línea de comandos desarrollada en **Python** (lenguaje fuente) con soporte de persistencia en archivos JSON, acompañada de una implementación de las funciones de guardado y carga en **JavaScript / Node.js** (lenguaje destino).

---

## 1. Estructura del Proyecto

```text
proyecto-gestor-tareas/
├── task_manager.py        # Aplicación principal y CLI interactiva en Python
├── test_task_manager.py   # Suite de pruebas unitarias automatizadas en Python
├── task_manager.js        # Implementación de guardado y carga en JavaScript (Node.js)
├── tasks.json             # Archivo de almacenamiento JSON por defecto (generado al guardar)
└── readme.md              # Documentación técnica y guía de uso del proyecto (este documento)
```

---

## 2. Requisitos y Configuración del Entorno

### Requisitos previos
* **Python 3.8 o superior:** Necesario para ejecutar la aplicación principal y las pruebas unitarias. Utiliza únicamente módulos de la biblioteca estándar (`json`, `os`, `unittest`, `tempfile`, `io`), por lo que no requiere instalar paquetes externos con `pip`.
* **Node.js 16 o superior:** Necesario únicamente si se desea ejecutar o probar el módulo `task_manager.js`. Utiliza el módulo nativo `fs`.

### Pasos de instalación
1. Clona o descarga los archivos del proyecto en una carpeta local.
2. Abre una terminal y ubícate dentro del directorio del proyecto:
   ```bash
   cd proyecto-gestor-tareas
   ```
3. Verifica que Python y Node.js estén disponibles en tu sistema:
   ```bash
   python --version
   node --version
   ```

---

## 3. Guía de Uso (Interfaz de Línea de Comandos)

Para iniciar el gestor de tareas en Python, ejecuta:

```bash
python task_manager.py
```

Al iniciar, el programa solicita comandos de forma continua mediante el indicador:
`Enter command (add/edit/done/view/save/load/quit):`

### Comandos disponibles

| Comando | Descripción | Entradas solicitadas |
| :--- | :--- | :--- |
| `add` | Agrega una nueva tarea en estado `Pending`. | **Día** (`Monday`–`Sunday` o `General`) y **descripción** de la tarea. |
| `edit` | Modifica la descripción de una tarea existente conservando su estado. | **Día**, **índice numérico** (empezando en `0`) y **nueva descripción**. |
| `done` | Marca una tarea existente como completada (`Done`). | **Día** e **índice numérico** de la tarea. |
| `view` | Muestra las tareas de un día específico o de toda la semana. | **Día** (opcional; dejar en blanco muestra todos los días y `General`). |
| `save` | Exporta todas las tareas actuales a un archivo JSON. | **Nombre del archivo** (si se deja vacío, usa `tasks.json`). |
| `load` | Carga tareas desde un archivo JSON existente en memoria. | **Nombre del archivo** (si se deja vacío, usa `tasks.json`). |
| `quit` | Finaliza la ejecución del programa. | Ninguna. |

### Ejemplo de sesión interactiva

```text
Enter command (add/edit/done/view/save/load/quit): add
Enter day: Monday
Enter task: First Task
Enter command (add/edit/done/view/save/load/quit): done
Enter day: Monday
Enter task index: 0
Enter command (add/edit/done/view/save/load/quit): add
Enter day: Friday
Enter task: Task 2
Enter command (add/edit/done/view/save/load/quit): save
Enter filename (default: tasks.json): tasks.json
Tasks saved to tasks.json.
Enter command (add/edit/done/view/save/load/quit): view
Enter day (or leave blank to view all): 
Monday:
  0: First Task - Done
Tuesday:
Wednesday:
Thursday:
Friday:
  0: Task 2 - Pending
Saturday:
Sunday:
General:
Enter command (add/edit/done/view/save/load/quit): quit
```

---

## 4. Estructura de Datos JSON

Las tareas se almacenan en un diccionario (objeto JSON) indexado por los siete días de la semana y la categoría `General`. Cada tarea es un objeto con dos claves obligatorias: `task` (texto) y `status` (`"Pending"` o `"Done"`).

```json
{
  "Monday": [
    {
      "task": "First Task",
      "status": "Done"
    }
  ],
  "Tuesday": [],
  "Wednesday": [],
  "Thursday": [],
  "Friday": [
    {
      "task": "Task 2",
      "status": "Pending"
    }
  ],
  "Saturday": [],
  "Sunday": [],
  "General": []
}
```

---

## 5. Explicación del Código Fuente: Python (`task_manager.py`)

El módulo en Python encapsula la lógica de negocio dentro de la clase `TaskManager` y separa la interacción por consola en la función `run_cli()`.

### Clase `TaskManager`
* **`VALID_DAYS` y `__init__(self, storage_file="tasks.json")`:** Define las claves permitidas (`Monday` a `Sunday` y `General`). Al instanciarse, crea una estructura vacía mediante `_default_structure()` e intenta cargar automáticamente `storage_file` si ya existe en disco.
* **`normalize_day(self, day_input)`:** Limpia espacios y capitaliza la entrada del usuario (por ejemplo, `"monday"` o `" GENERAL "` pasan a `"Monday"` y `"General"`), devolviendo `None` si el día no es válido.
* **`add_task(self, day, description)`:** Valida el día y verifica que la descripción no esté vacía. Inserta un diccionario `{"task": description.strip(), "status": "Pending"}` en la lista correspondiente y devuelve el índice asignado.
* **`mark_done(self, day, index)`:** Valida el día y el rango del índice mediante `_validate_index()`, actualizando el campo `"status"` a `"Done"`.
* **`edit_task(self, day, index, new_description)`:** Valida el día, el índice y la nueva descripción, reemplazando el valor de `"task"` sin alterar el estado actual (`Pending` o `Done`).
* **`view_tasks(self, day=None)` y `format_day_tasks(self, canonical_day, indent="")`:** Formatea las tareas como `<índice>: <tarea> - <estado>`. Si se especifica un día, devuelve únicamente las tareas de ese día; si se omite, recorre `VALID_DAYS` en orden e indenta cada tarea con dos espacios.
* **`save_tasks(self, filename="tasks.json")`:** Resuelve el nombre del archivo destino (usando `"tasks.json"` si la entrada está vacía) y serializa `self.tasks` con `json.dump(..., indent=2)` usando codificación UTF-8.
* **`load_tasks(self, filename="tasks.json")`:** Comprueba la existencia del archivo con `os.path.exists()`, lee y analiza su contenido con `json.load()`, verifica que sea un diccionario válido y reconstruye `self.tasks` garantizando que todas las claves de `VALID_DAYS` estén presentes.

### Función `run_cli()`
* Ejecuta un bucle infinito `while True` que lee comandos del usuario, captura excepciones (`ValueError`, `IndexError`, `FileNotFoundError`, `json.JSONDecodeError`, `OSError`) y muestra mensajes de error descriptivos sin interrumpir la sesión.

---

## 6. Explicación del Código Destino: JavaScript (`task_manager.js`)

El archivo `task_manager.js` traduce la estructura de datos y las operaciones de persistencia en archivos JSON al entorno **Node.js**, exportando la clase `TaskManager` y la constante `VALID_DAYS`.

### Componentes principales
* **`VALID_DAYS` y `defaultStructure()`:** Replican exactamente la misma estructura de ocho claves (`Monday`–`Sunday` y `General`) inicializadas con arreglos vacíos `[]`.
* **`saveTasks(filename = "tasks.json")`:**
  * Evalúa si `filename` contiene texto válido; de lo contrario, asigna `"tasks.json"`.
  * Serializa `this.tasks` con `JSON.stringify(this.tasks, null, 2)` y escribe el archivo de forma síncrona mediante `fs.writeFileSync(..., "utf-8")`.
  * Devuelve la ruta del archivo guardado.
* **`loadTasks(filename = "tasks.json")`:**
  * Verifica la existencia del archivo mediante `fs.existsSync(target)`. Si no existe, lanza un `Error`.
  * Lee el contenido con `fs.readFileSync(target, "utf-8")` y lo convierte a objeto mediante `JSON.parse()`.
  * Valida que el resultado sea un objeto plano y reconstruye cada día asegurando que cada elemento conserve las propiedades `task` y `status` (asignando `"Pending"` por defecto si falta el estado).
  * Asigna el objeto resultante a `this.tasks` y devuelve el nombre del archivo cargado.

### Ejemplo de uso en Node.js
```javascript
const { TaskManager } = require("./task_manager");

const manager = new TaskManager();
manager.loadTasks("tasks.json");
manager.tasks.Monday.push({ task: "Revisar documentación", status: "Pending" });
manager.saveTasks("tasks.json");
```

---

## 7. Pruebas Automatizadas (`test_task_manager.py`)

El archivo `test_task_manager.py` utiliza el módulo `unittest` junto con `tempfile.TemporaryDirectory` para ejecutar pruebas aisladas sin modificar los archivos reales del usuario.

### Casos cubiertos
1. **`test_saved_json_schema_matches_expected`:** Verifica que el archivo JSON generado tenga exactamente las claves `'task'` y `'status'` con la estructura esperada.
2. **`test_save_and_load_custom_filename`:** Comprueba que las tareas guardadas en un archivo personalizado puedan recuperarse íntegramente desde una nueva instancia de `TaskManager`.
3. **`test_cli_save_and_load_flow`:** Simula entradas de usuario con `unittest.mock.patch` para validar de extremo a extremo los comandos `add`, `done`, `save`, `load`, `view` y `quit`.

### Ejecución de las pruebas
```bash
python -m unittest test_task_manager.py -v
```
