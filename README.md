# Cliente TCP para Monitor de Procesos

Este proyecto implementa una aplicación cliente completa para conectarse al servidor de procesos y recibir datos en tiempo real sobre el estado de los procesos, uso de memoria y CPU.

## Características

✅ **Cliente TCP robusto**: Conexión confiable al servidor con manejo de errores  
✅ **Interfaz gráfica moderna**: Similar al Administrador de recursos de Windows  
✅ **Historial local CRUD**: Sistema completo de gestión del historial de consultas  
✅ **Actualización en tiempo real**: Refresh automático configurable  
✅ **Métricas del sistema**: Gráficas en tiempo real de CPU, memoria, disco y red  
✅ **Visualización avanzada**: Gráficas interactivas con matplotlib  
✅ **Cliente de consola**: Alternativa de línea de comandos  
✅ **Exportación de datos**: Guardar historial y estadísticas  
✅ **Gestión de sesiones**: Tracking de conexiones y actividad  
✅ **Procesos reales**: Monitoreo de procesos del sistema operativo  

## Estructura del Proyecto

```
process_monitor_client/
├── main.py                 # Punto de entrada principal (GUI)
├── console_client.py       # Cliente de línea de comandos
├── tcp_client.py          # Módulo de comunicación TCP
├── process_monitor_ui.py   # Interfaz gráfica principal
├── metrics_visualizer.py   # Visualizador de métricas en tiempo real
├── history_manager.py     # Gestor de historial local CRUD
├── install_dependencies.py # Script de instalación de dependencias
├── process_history.json   # Archivo de historial (se crea automáticamente)
└── README.md              # Este archivo
```

## Requisitos

- Python 3.7 o superior
- Tkinter (incluido en la mayoría de instalaciones de Python)
- matplotlib (para gráficas de métricas): `pip install matplotlib`
- Servidor de procesos ejecutándose (del proyecto tcprocesses con psutil)

## Instalación y Uso

### 0. Instalar dependencias

```bash
cd process_monitor_client
python install_dependencies.py
```

O manualmente:
```bash
pip install -r .\requirements.txt
```

### 1. Verificar que el servidor esté funcionando

Primero, asegúrate de que el servidor de procesos esté ejecutándose:

```bash
cd ../tcprocesses
pip install psutil  # Si no está instalado
python main.py
```

### 2. Ejecutar la aplicación con interfaz gráfica

```bash
cd process_monitor_client
python main.py
```

### 3. Ejecutar el cliente de consola

```bash
cd process_monitor_client
python console_client.py
```

## Uso de la Interfaz Gráfica

### Conexión al Servidor

1. **Configurar conexión**: Ingresa la IP y puerto del servidor (por defecto: localhost:12345)
2. **Conectar**: Haz clic en "Conectar" para establecer la conexión
3. **Estado**: El indicador verde/rojo muestra el estado de la conexión

### Gestión de Procesos

1. **Crear proceso**: 
   - Ingresa nombre y selecciona prioridad
   - Haz clic en "Crear Proceso"

2. **Listar procesos**:
   - Haz clic en "Actualizar" o activa la actualización automática
   - Los procesos se muestran en formato tabla

3. **Eliminar proceso**:
   - Clic derecho en un proceso → "Eliminar Proceso"
   - Confirma la eliminación

4. **Modificar proceso**:
   - Clic derecho en un proceso → "Modificar Proceso"
   - Selecciona campo y nuevo valor

### Actualización Automática

- **Activar**: Marca "Actualización automática"
- **Configurar intervalo**: Ajusta los segundos entre actualizaciones
- **Manual**: Usa el botón "Actualizar" cuando lo necesites

### Métricas del Sistema en Tiempo Real

**Pestaña Métricas del Sistema** (nueva funcionalidad):
- **Gráficas en tiempo real**: CPU, Memoria, Disco, Red
- **Vista de resumen**: 4 gráficas simultáneas
- **Control de monitoreo**: Iniciar/detener, configurar intervalo
- **Histórico**: Hasta 100 puntos de datos por métrica

**Características de las gráficas**:
- Actualización automática configurable (1-30 segundos)
- Zoom y navegación interactiva
- Datos históricos persistentes durante la sesión
- Visualización optimizada para recursos del sistema

### Historial y CRUD

**Pestaña Historial**:
- Ver todas las consultas realizadas
- Filtrar por fecha/comando
- Ver detalles completos de cada consulta
- Eliminar consultas específicas
- Limpiar todo el historial
- Exportar a archivo de texto

### Estadísticas

**Pestaña Estadísticas**:
- Total de consultas (exitosas/fallidas)
- Procesos en cache local
- Información de sesiones
- Estadísticas de uso temporal

## Uso del Cliente de Consola

### Comandos de Conexión

```bash
conectar                    # Conecta a localhost:12345
conectar 192.168.1.100     # Conecta a IP específica
conectar servidor.com 8080 # Conecta a host y puerto específicos
desconectar                # Desconecta del servidor
```

### Comandos de Procesos

```bash
crear MiProceso alta       # Crea un proceso con prioridad alta
listar                     # Lista todos los procesos
eliminar 1                 # Elimina el proceso con PID 1
modificar 2 prioridad media # Modifica la prioridad del proceso 2
metricas                   # Obtiene métricas actuales del sistema
historial_cpu 20           # Obtiene últimos 20 puntos de CPU
procesos_reales            # Lista procesos reales del sistema
info_sistema              # Información del sistema
ayuda                      # Muestra ayuda del servidor
```

### Comandos del Cliente

```bash
historial                  # Muestra últimas 10 consultas
historial 25              # Muestra últimas 25 consultas
historial detalle 5       # Muestra detalles de la consulta ID 5
limpiar_historial         # Limpia el historial local
estadisticas              # Muestra estadísticas de uso
exportar mi_historial.txt # Exporta historial a archivo
auto on 3                 # Activa auto-refresh cada 3 segundos
auto off                  # Desactiva auto-refresh
ayuda_cliente             # Muestra esta ayuda
salir                     # Sale de la aplicación
```

## Funcionalidades CRUD del Historial

### Create (Crear)
- Cada comando enviado se guarda automáticamente
- Incluye timestamp, comando, respuesta y estado

### Read (Leer)
- **GUI**: Pestaña "Historial" con tabla filtrable
- **Consola**: Comando `historial` con opciones de límite y detalle

### Update (Actualizar)
- Cache de procesos se actualiza automáticamente
- Estadísticas se recalculan en tiempo real

### Delete (Eliminar)
- **GUI**: Botón "Limpiar Historial" o eliminar consultas específicas
- **Consola**: Comando `limpiar_historial`

## Protocolo de Comunicación

El cliente maneja el protocolo del servidor:

```
CREAR|nombre|prioridad     → OK|mensaje / ERROR|mensaje
LISTAR                     → DATOS|lista_procesos
ELIMINAR|id               → OK|mensaje / ERROR|mensaje  
MODIFICAR|id|campo|valor  → OK|mensaje / ERROR|mensaje
METRICAS                  → DATOS|json_metricas
HISTORIAL_CPU|limite      → DATOS|json_historial
PROCESOS_REALES           → DATOS|json_procesos
INFO_SISTEMA              → DATOS|json_info_sistema
SALIR                     → SALIR|mensaje
```

## Archivos Generados

- **process_history.json**: Historial local persistente con estructura:
  ```json
  {
    "queries": [...],      # Historial de consultas
    "processes": {...},    # Cache de procesos
    "sessions": [...]      # Información de sesiones
  }
  ```

## Manejo de Errores

- **Conexión perdida**: Reconexión automática opcional
- **Timeouts**: Manejo configurable de timeouts
- **Errores del servidor**: Mostrados claramente al usuario
- **Persistencia**: Los datos se guardan aunque la aplicación se cierre inesperadamente

## Ejemplos de Uso

### Escenario 1: Monitoreo en tiempo real
1. Conectar al servidor
2. Activar actualización automática (5 segundos)
3. Observar la lista de procesos actualizándose
4. Crear/modificar procesos y ver cambios inmediatos

### Escenario 2: Gestión mediante consola
1. Ejecutar `python console_client.py`
2. `conectar`
3. `crear WebServer alta`
4. `listar`
5. `auto on 3` para monitoring automático

### Escenario 3: Análisis histórico
1. Realizar varias operaciones
2. Ir a pestaña "Historial"
3. Revisar todas las consultas realizadas
4. Exportar para análisis posterior
5. Ver estadísticas de uso

## Solución de Problemas

**No se puede conectar al servidor**:
- Verificar que el servidor esté ejecutándose
- Comprobar IP y puerto correctos
- Verificar firewall/conectividad de red

**Aplicación GUI no inicia**:
- Verificar que Tkinter esté instalado
- Ejecutar `python -m tkinter` para probar

**Historial no se guarda**:
- Verificar permisos de escritura en el directorio
- Revisar espacio en disco disponible

## Personalización

### Cambiar configuración por defecto
Editar las variables en `tcp_client.py`:
```python
DEFAULT_HOST = "mi_servidor.com"
DEFAULT_PORT = 8080
DEFAULT_TIMEOUT = 15
```

### Modificar interfaz
La interfaz está modularizada en `process_monitor_ui.py`, se puede personalizar fácilmente cada pestaña y componente.

### Extender funcionalidad
- Añadir nuevos tipos de consultas en `history_manager.py`
- Implementar filtros avanzados en la GUI
- Añadir notificaciones o alertas

---

**Autor**: Sistema de Monitoreo de Procesos  
**Versión**: 1.0  
**Licencia**: Proyecto Educativo
