# main.py
# Author: Aplicación cliente para monitoreo de procesos
# Description: Punto de entrada principal para la aplicación cliente

import sys
import os
from process_monitor_ui import ProcessMonitorUI

def main():
    """
    Función principal que inicia la aplicación cliente
    """
    print("Iniciando Monitor de Procesos - Cliente TCP")
    print("=" * 50)
    print("Características:")
    print("- Conexión TCP al servidor de procesos")
    print("- Interfaz gráfica similar al Administrador de recursos de Windows")
    print("- Historial local de consultas con funcionalidad CRUD")
    print("- Actualización automática en tiempo real")
    print("- Exportación de datos y estadísticas")
    print()
    
    try:
        # Crear y ejecutar la aplicación
        app = ProcessMonitorUI()
        app.run()
        
    except KeyboardInterrupt:
        print("\nAplicación interrumpida por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"Error inesperado: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
