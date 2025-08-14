# setup_check.py
# Author: Script de verificación de configuración
# Description: Verifica que el sistema esté listo para ejecutar el cliente

import sys
import os
import subprocess
import platform

def check_python_version():
    """Verifica la versión de Python"""
    print("1. Verificando versión de Python...")
    version = sys.version_info
    
    if version.major >= 3 and version.minor >= 7:
        print(f"   ✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"   ✗ Python {version.major}.{version.minor}.{version.micro} - Requiere Python 3.7+")
        return False

def check_tkinter():
    """Verifica que Tkinter esté disponible"""
    print("2. Verificando Tkinter...")
    try:
        import tkinter as tk
        # Intentar crear una ventana de prueba
        root = tk.Tk()
        root.withdraw()  # Ocultar la ventana
        root.destroy()
        print("   ✓ Tkinter disponible - OK")
        return True
    except ImportError:
        print("   ✗ Tkinter no disponible")
        print("     Instale Tkinter según su sistema operativo:")
        print("     - Ubuntu/Debian: sudo apt-get install python3-tk")
        print("     - CentOS/RHEL: sudo yum install tkinter")
        print("     - Windows/macOS: Normalmente incluido con Python")
        return False
    except Exception as e:
        print(f"   ✗ Error al probar Tkinter: {e}")
        return False

def check_required_modules():
    """Verifica que los módulos requeridos estén disponibles"""
    print("3. Verificando módulos requeridos...")
    
    required_modules = [
        'socket', 'threading', 'json', 'datetime', 
        'os', 'time', 'unittest', 'tempfile'
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✓ {module}")
        except ImportError:
            print(f"   ✗ {module}")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"   Módulos faltantes: {', '.join(missing_modules)}")
        return False
    else:
        print("   ✓ Todos los módulos disponibles - OK")
        return True

def check_project_files():
    """Verifica que los archivos del proyecto existan"""
    print("4. Verificando archivos del proyecto...")
    
    required_files = [
        'main.py',
        'console_client.py', 
        'tcp_client.py',
        'process_monitor_ui.py',
        'history_manager.py',
        'test_client.py'
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"   ✓ {file}")
        else:
            print(f"   ✗ {file}")
            missing_files.append(file)
    
    if missing_files:
        print(f"   Archivos faltantes: {', '.join(missing_files)}")
        return False
    else:
        print("   ✓ Todos los archivos del proyecto presentes - OK")
        return True

def check_server_connectivity():
    """Verifica si el servidor está disponible"""
    print("5. Verificando conectividad con el servidor...")
    
    try:
        import socket
        
        # Intentar conexión al servidor por defecto
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('localhost', 12345))
        sock.close()
        
        if result == 0:
            print("   ✓ Servidor disponible en localhost:12345 - OK")
            return True
        else:
            print("   ⚠ Servidor no disponible en localhost:12345")
            print("     Asegúrese de ejecutar el servidor antes de usar el cliente:")
            print("     cd ../tcprocesses && python main.py")
            return False
            
    except Exception as e:
        print(f"   ⚠ Error verificando servidor: {e}")
        return False

def check_permissions():
    """Verifica permisos de escritura para el historial"""
    print("6. Verificando permisos de escritura...")
    
    try:
        # Intentar escribir un archivo de prueba
        test_file = "test_permissions.tmp"
        with open(test_file, 'w') as f:
            f.write("test")
        
        os.remove(test_file)
        print("   ✓ Permisos de escritura - OK")
        return True
        
    except Exception as e:
        print(f"   ✗ Error de permisos de escritura: {e}")
        return False

def show_system_info():
    """Muestra información del sistema"""
    print("\nINFORMACIÓN DEL SISTEMA:")
    print("-" * 40)
    print(f"Sistema operativo: {platform.system()} {platform.release()}")
    print(f"Arquitectura: {platform.machine()}")
    print(f"Python ejecutable: {sys.executable}")
    print(f"Directorio actual: {os.getcwd()}")

def show_usage_instructions():
    """Muestra instrucciones de uso"""
    print("\nINSTRUCCIONES DE USO:")
    print("-" * 40)
    print("1. Para ejecutar la interfaz gráfica:")
    print("   python main.py")
    print()
    print("2. Para ejecutar el cliente de consola:")
    print("   python console_client.py")
    print()
    print("3. Para ejecutar las pruebas:")
    print("   python test_client.py")
    print()
    print("4. En Windows, puede usar:")
    print("   run_client.bat")
    print()
    print("5. Asegúrese de que el servidor esté ejecutándose:")
    print("   cd ../tcprocesses")
    print("   python main.py")

def main():
    """Función principal de verificación"""
    print("=" * 60)
    print("  VERIFICACIÓN DE CONFIGURACIÓN - CLIENTE TCP")
    print("=" * 60)
    print()
    
    checks = [
        check_python_version(),
        check_tkinter(),
        check_required_modules(), 
        check_project_files(),
        check_permissions(),
        check_server_connectivity()
    ]
    
    print("\n" + "=" * 60)
    print("RESUMEN DE VERIFICACIÓN:")
    print("=" * 60)
    
    passed = sum(checks[:-1])  # Excluir verificación del servidor del conteo crítico
    total_critical = len(checks) - 1
    
    print(f"Verificaciones críticas pasadas: {passed}/{total_critical}")
    
    if passed == total_critical:
        print("✓ ¡Sistema listo para ejecutar el cliente!")
        
        if checks[-1]:  # Si el servidor también está disponible
            print("✓ ¡Servidor también disponible!")
        else:
            print("⚠ Recuerde iniciar el servidor antes de usar el cliente")
        
        show_usage_instructions()
        
    else:
        print("✗ Hay problemas que deben resolverse antes de ejecutar el cliente")
        print("\nProblemas encontrados:")
        
        if not checks[0]:
            print("- Actualizar Python a versión 3.7 o superior")
        if not checks[1]:
            print("- Instalar o habilitar Tkinter")
        if not checks[2]:
            print("- Instalar módulos faltantes de Python")
        if not checks[3]:
            print("- Verificar que todos los archivos del proyecto estén presentes")
        if not checks[4]:
            print("- Verificar permisos de escritura en el directorio")
    
    show_system_info()
    
    print("\n" + "=" * 60)
    print("VERIFICACIÓN COMPLETADA")
    print("=" * 60)

if __name__ == "__main__":
    main()
