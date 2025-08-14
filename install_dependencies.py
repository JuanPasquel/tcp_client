# install_dependencies.py
# Author: Script de instalación de dependencias
# Description: Instala las dependencias necesarias para el cliente y servidor

import subprocess
import sys
import os

def install_package(package):
    """Instala un paquete usando pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    print("=" * 60)
    print("  INSTALACIÓN DE DEPENDENCIAS")
    print("=" * 60)
    print()
    
    # Dependencias necesarias
    client_packages = [
        "matplotlib>=3.5.0"
    ]
    
    server_packages = [
        "psutil>=5.8.0"
    ]
    
    print("Instalando dependencias para el CLIENTE...")
    print("-" * 40)
    
    for package in client_packages:
        print(f"Instalando {package}...")
        if install_package(package):
            print(f"✓ {package} instalado correctamente")
        else:
            print(f"✗ Error instalando {package}")
    
    print()
    print("Instalando dependencias para el SERVIDOR...")
    print("-" * 40)
    
    for package in server_packages:
        print(f"Instalando {package}...")
        if install_package(package):
            print(f"✓ {package} instalado correctamente")
        else:
            print(f"✗ Error instalando {package}")
    
    print()
    print("=" * 60)
    print("INSTALACIÓN COMPLETADA")
    print("=" * 60)
    print()
    print("Ahora puede ejecutar:")
    print("1. Servidor: cd ../tcprocesses && python main.py")
    print("2. Cliente GUI: python main.py")
    print("3. Cliente Consola: python console_client.py")

if __name__ == "__main__":
    main()
