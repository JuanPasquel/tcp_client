# migrate_history.py
# Author: Script de migración de historial
# Description: Migra el historial del formato antiguo al nuevo formato con archivos separados

import json
import os
from datetime import datetime

def migrate_old_history():
    """Migra el historial del formato antiguo al nuevo"""
    
    old_file = "process_history.json"
    
    if not os.path.exists(old_file):
        print("No se encontró archivo de historial antiguo para migrar")
        return False
    
    print(f"Migrando historial desde {old_file}...")
    
    try:
        # Cargar datos antiguos
        with open(old_file, 'r', encoding='utf-8') as f:
            old_data = json.load(f)
        
        # Crear directorio para el nuevo formato
        new_dir = "history"
        if not os.path.exists(new_dir):
            os.makedirs(new_dir)
        
        # Migrar consultas
        if "queries" in old_data:
            queries_file = os.path.join(new_dir, "queries.json")
            with open(queries_file, 'w', encoding='utf-8') as f:
                json.dump(old_data["queries"], f, indent=2, ensure_ascii=False)
            print(f"✓ Migradas {len(old_data['queries'])} consultas")
        
        # Migrar procesos
        if "processes" in old_data:
            processes_file = os.path.join(new_dir, "processes_cache.json")
            with open(processes_file, 'w', encoding='utf-8') as f:
                json.dump(old_data["processes"], f, indent=2, ensure_ascii=False)
            print(f"✓ Migrados {len(old_data['processes'])} procesos en cache")
        
        # Migrar sesiones
        if "sessions" in old_data:
            sessions_file = os.path.join(new_dir, "sessions.json")
            with open(sessions_file, 'w', encoding='utf-8') as f:
                json.dump(old_data["sessions"], f, indent=2, ensure_ascii=False)
            print(f"✓ Migradas {len(old_data['sessions'])} sesiones")
        
        # Crear archivos vacíos para nuevas funcionalidades
        new_files = {
            "metrics_history.json": {"cpu": [], "memory": [], "disk": [], "network": []},
            "real_processes.json": [],
            "system_info.json": {},
            "config.json": {
                "created": datetime.now().isoformat(),
                "version": "2.0",
                "migrated_from": old_file,
                "migration_date": datetime.now().isoformat()
            }
        }
        
        for filename, default_data in new_files.items():
            filepath = os.path.join(new_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(default_data, f, indent=2, ensure_ascii=False)
            print(f"✓ Creado {filename}")
        
        # Crear backup del archivo antiguo
        backup_file = f"{old_file}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        os.rename(old_file, backup_file)
        print(f"✓ Archivo antiguo respaldado como {backup_file}")
        
        print("\n" + "="*50)
        print("MIGRACIÓN COMPLETADA EXITOSAMENTE")
        print("="*50)
        print(f"Datos migrados al directorio: {new_dir}")
        print(f"Archivo antiguo respaldado: {backup_file}")
        print("\nEl nuevo formato incluye:")
        print("- Archivos separados por tipo de datos")
        print("- Soporte para métricas del sistema")
        print("- Historial de procesos reales")
        print("- Información del sistema")
        print("- Configuración mejorada")
        
        return True
        
    except Exception as e:
        print(f"Error durante la migración: {e}")
        return False

def main():
    """Función principal de migración"""
    print("=" * 60)
    print("  MIGRACIÓN DE HISTORIAL - FORMATO MEJORADO")
    print("=" * 60)
    print()
    
    print("Este script migra el historial del formato antiguo (process_history.json)")
    print("al nuevo formato con archivos separados por tipo de datos.")
    print()
    
    if migrate_old_history():
        print("\n¡Migración completada! Ahora puede usar el nuevo HistoryManager.")
    else:
        print("\nNo se requiere migración o ocurrió un error.")

if __name__ == "__main__":
    main()
