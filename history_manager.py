# history_manager.py
# Author: Gestor de historial local
# Description: Módulo CRUD para manejar el historial de consultas y procesos

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional

class HistoryManager:
    """Gestor para el historial local de consultas y procesos con archivos separados"""
    
    def __init__(self, base_path: str = "history"):
        self.base_path = base_path
        
        # Crear directorio base si no existe
        if not os.path.exists(self.base_path):
            os.makedirs(self.base_path)
        
        # Archivos específicos para cada tipo de dato
        self.files = {
            "queries": os.path.join(self.base_path, "queries.json"),
            "processes": os.path.join(self.base_path, "processes_cache.json"),
            "sessions": os.path.join(self.base_path, "sessions.json"),
            "metrics": os.path.join(self.base_path, "metrics_history.json"),
            "real_processes": os.path.join(self.base_path, "real_processes.json"),
            "system_info": os.path.join(self.base_path, "system_info.json"),
            "config": os.path.join(self.base_path, "config.json")
        }
        
        # Datos en memoria
        self.data = {
            "queries": [],
            "processes": {},
            "sessions": [],
            "metrics": {"cpu": [], "memory": [], "disk": [], "network": []},
            "real_processes": [],
            "system_info": {},
            "config": {"created": datetime.now().isoformat(), "version": "2.0"}
        }
        
        # Cargar todos los archivos
        self.load_all_data()
    
    def load_file(self, file_type: str, default_value=None):
        """Carga un archivo específico"""
        if default_value is None:
            default_value = [] if file_type in ["queries", "sessions", "real_processes"] else {}
        
        file_path = self.files.get(file_type)
        if file_path and os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error cargando {file_type}: {e}")
        return default_value
    
    def save_file(self, file_type: str, data):
        """Guarda un archivo específico"""
        file_path = self.files.get(file_type)
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"Error guardando {file_type}: {e}")
    
    def load_all_data(self):
        """Carga todos los archivos de datos"""
        for data_type in self.data.keys():
            self.data[data_type] = self.load_file(data_type, self.data[data_type])
    
    def save_all_data(self):
        """Guarda todos los archivos de datos"""
        for data_type, data in self.data.items():
            self.save_file(data_type, data)
    
    # Métodos específicos para cada tipo de archivo
    def save_queries(self):
        """Guarda solo el archivo de consultas"""
        self.save_file("queries", self.data["queries"])
    
    def save_processes(self):
        """Guarda solo el archivo de procesos"""
        self.save_file("processes", self.data["processes"])
    
    def save_sessions(self):
        """Guarda solo el archivo de sesiones"""
        self.save_file("sessions", self.data["sessions"])
    
    def save_metrics(self):
        """Guarda solo el archivo de métricas"""
        self.save_file("metrics", self.data["metrics"])
    
    def save_real_processes(self):
        """Guarda solo el archivo de procesos reales"""
        self.save_file("real_processes", self.data["real_processes"])
    
    def save_system_info(self):
        """Guarda solo el archivo de información del sistema"""
        self.save_file("system_info", self.data["system_info"])
    
    # CRUD para Consultas
    def add_query(self, command: str, response: str, status: str = "OK"):
        """Añade una consulta al historial"""
        query = {
            "id": len(self.data["queries"]) + 1,
            "timestamp": datetime.now().isoformat(),
            "command": command,
            "response": response,
            "status": status
        }
        self.data["queries"].append(query)
        self.save_queries()
        return query["id"]
    
    def get_queries(self, limit: int = 50) -> List[Dict]:
        """Obtiene las últimas consultas"""
        return self.data["queries"][-limit:]
    
    def get_query_by_id(self, query_id: int) -> Optional[Dict]:
        """Obtiene una consulta específica por ID"""
        for query in self.data["queries"]:
            if query["id"] == query_id:
                return query
        return None
    
    def delete_query(self, query_id: int) -> bool:
        """Elimina una consulta del historial"""
        for i, query in enumerate(self.data["queries"]):
            if query["id"] == query_id:
                del self.data["queries"][i]
                self.save_queries()
                return True
        return False
    
    def clear_queries(self):
        """Limpia todo el historial de consultas"""
        self.data["queries"] = []
        self.save_queries()
    
    # CRUD para Procesos (Cache local)
    def update_process_cache(self, processes_data: str):
        """Actualiza el cache local de procesos"""
        try:
            # Parsear la respuesta del servidor
            if processes_data == "Sin procesos.":
                self.data["processes"] = {}
            else:
                processes = {}
                for line in processes_data.split('\n'):
                    if ':' in line:
                        pid, info = line.split(':', 1)
                        # Parsear la información del proceso (formato: {'nombre': 'X', 'prioridad': 'Y', 'estado': 'Z'})
                        try:
                            process_info = eval(info.strip())
                            processes[pid.strip()] = {
                                **process_info,
                                "last_seen": datetime.now().isoformat()
                            }
                        except:
                            # Si no se puede parsear, guardar como string
                            processes[pid.strip()] = {
                                "info": info.strip(),
                                "last_seen": datetime.now().isoformat()
                            }
                
                self.data["processes"] = processes
            
            self.save_processes()
        except Exception as e:
            print(f"Error actualizando cache de procesos: {e}")
    
    def get_cached_processes(self) -> Dict:
        """Obtiene los procesos del cache local"""
        return self.data["processes"]
    
    def get_process_by_id(self, pid: str) -> Optional[Dict]:
        """Obtiene un proceso específico del cache"""
        return self.data["processes"].get(pid)
    
    def remove_process_from_cache(self, pid: str) -> bool:
        """Elimina un proceso del cache local"""
        if pid in self.data["processes"]:
            del self.data["processes"][pid]
            self.save_processes()
            return True
        return False
    
    # Gestión de sesiones
    def start_session(self, server_info: str):
        """Inicia una nueva sesión"""
        session = {
            "id": len(self.data["sessions"]) + 1,
            "start_time": datetime.now().isoformat(),
            "server_info": server_info,
            "end_time": None,
            "queries_count": 0
        }
        self.data["sessions"].append(session)
        self.save_sessions()
        return session["id"]
    
    def end_session(self, session_id: int):
        """Finaliza una sesión"""
        for session in self.data["sessions"]:
            if session["id"] == session_id:
                session["end_time"] = datetime.now().isoformat()
                session["queries_count"] = len([q for q in self.data["queries"] 
                                               if q.get("session_id") == session_id])
                self.save_sessions()
                break
    
    def get_sessions(self, limit: int = 10) -> List[Dict]:
        """Obtiene las últimas sesiones"""
        return self.data["sessions"][-limit:]
    
    # Gestión de métricas del sistema
    def add_metrics_data(self, metrics_type: str, data_point: Dict):
        """Añade un punto de datos de métricas"""
        if metrics_type in self.data["metrics"]:
            # Mantener solo los últimos 1000 puntos por tipo
            if len(self.data["metrics"][metrics_type]) >= 1000:
                self.data["metrics"][metrics_type].pop(0)
            
            data_point["timestamp"] = datetime.now().isoformat()
            self.data["metrics"][metrics_type].append(data_point)
            self.save_metrics()
    
    def get_metrics_history(self, metrics_type: str, limit: int = 100) -> List[Dict]:
        """Obtiene el historial de métricas por tipo"""
        if metrics_type in self.data["metrics"]:
            return self.data["metrics"][metrics_type][-limit:]
        return []
    
    def clear_metrics(self, metrics_type: str = None):
        """Limpia las métricas. Si no se especifica tipo, limpia todas"""
        if metrics_type and metrics_type in self.data["metrics"]:
            self.data["metrics"][metrics_type] = []
        else:
            self.data["metrics"] = {"cpu": [], "memory": [], "disk": [], "network": []}
        self.save_metrics()
    
    # Gestión de procesos reales del sistema
    def update_real_processes(self, processes_list: List[Dict]):
        """Actualiza la lista de procesos reales del sistema"""
        timestamp = datetime.now().isoformat()
        
        # Mantener solo los últimos 10 snapshots
        if len(self.data["real_processes"]) >= 10:
            self.data["real_processes"].pop(0)
        
        snapshot = {
            "timestamp": timestamp,
            "processes": processes_list,
            "count": len(processes_list)
        }
        
        self.data["real_processes"].append(snapshot)
        self.save_real_processes()
    
    def get_real_processes_history(self, limit: int = 5) -> List[Dict]:
        """Obtiene el historial de procesos reales"""
        return self.data["real_processes"][-limit:]
    
    def get_latest_real_processes(self) -> List[Dict]:
        """Obtiene la lista más reciente de procesos reales"""
        if self.data["real_processes"]:
            return self.data["real_processes"][-1]["processes"]
        return []
    
    # Gestión de información del sistema
    def update_system_info(self, system_info: Dict):
        """Actualiza la información del sistema"""
        self.data["system_info"] = {
            **system_info,
            "last_updated": datetime.now().isoformat()
        }
        self.save_system_info()
    
    def get_system_info(self) -> Dict:
        """Obtiene la información del sistema"""
        return self.data["system_info"]
    
    # Estadísticas mejoradas
    def get_statistics(self) -> Dict:
        """Obtiene estadísticas completas del historial"""
        queries = self.data["queries"]
        processes = self.data["processes"]
        sessions = self.data["sessions"]
        metrics = self.data["metrics"]
        real_processes = self.data["real_processes"]
        
        # Estadísticas de métricas
        metrics_stats = {}
        for metric_type, metric_data in metrics.items():
            if metric_data:
                values = [m.get("value", 0) for m in metric_data if "value" in m]
                if values:
                    metrics_stats[metric_type] = {
                        "count": len(values),
                        "avg": sum(values) / len(values),
                        "max": max(values),
                        "min": min(values)
                    }
        
        return {
            "total_queries": len(queries),
            "successful_queries": len([q for q in queries if q.get("status") == "OK"]),
            "failed_queries": len([q for q in queries if q.get("status") != "OK"]),
            "cached_processes": len(processes),
            "total_sessions": len(sessions),
            "metrics_snapshots": {k: len(v) for k, v in metrics.items()},
            "metrics_statistics": metrics_stats,
            "real_processes_snapshots": len(real_processes),
            "last_query_time": queries[-1]["timestamp"] if queries else None,
            "last_session_time": sessions[-1]["start_time"] if sessions else None,
            "last_metrics_time": max([
                metric_data[-1]["timestamp"] for metric_data in metrics.values() 
                if metric_data
            ], default=None),
            "system_info_available": bool(self.data["system_info"]),
            "storage_files": list(self.files.keys())
        }
    
    # Utilidades de limpieza y mantenimiento
    def cleanup_old_data(self, days_to_keep: int = 30):
        """Limpia datos antiguos basándose en la fecha"""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        cutoff_str = cutoff_date.isoformat()
        
        # Limpiar consultas antiguas
        self.data["queries"] = [
            q for q in self.data["queries"] 
            if q.get("timestamp", "") > cutoff_str
        ]
        
        # Limpiar sesiones antiguas
        self.data["sessions"] = [
            s for s in self.data["sessions"] 
            if s.get("start_time", "") > cutoff_str
        ]
        
        # Limpiar métricas antiguas
        for metric_type in self.data["metrics"]:
            self.data["metrics"][metric_type] = [
                m for m in self.data["metrics"][metric_type] 
                if m.get("timestamp", "") > cutoff_str
            ]
        
        # Limpiar procesos reales antiguos
        self.data["real_processes"] = [
            p for p in self.data["real_processes"] 
            if p.get("timestamp", "") > cutoff_str
        ]
        
        # Guardar todos los archivos actualizados
        self.save_all_data()
        
        print(f"Datos anteriores a {cutoff_date.strftime('%Y-%m-%d')} eliminados")
    
    def get_storage_info(self) -> Dict:
        """Obtiene información sobre el almacenamiento de archivos"""
        info = {"files": {}, "total_size": 0}
        
        for file_type, file_path in self.files.items():
            if os.path.exists(file_path):
                size = os.path.getsize(file_path)
                info["files"][file_type] = {
                    "path": file_path,
                    "size_bytes": size,
                    "size_kb": round(size / 1024, 2),
                    "exists": True
                }
                info["total_size"] += size
            else:
                info["files"][file_type] = {
                    "path": file_path,
                    "exists": False
                }
        
        info["total_size_kb"] = round(info["total_size"] / 1024, 2)
        return info
    
    def export_all_data(self, export_path: str = "export"):
        """Exporta todos los datos a un directorio específico"""
        if not os.path.exists(export_path):
            os.makedirs(export_path)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for data_type, data in self.data.items():
            export_file = os.path.join(export_path, f"{data_type}_{timestamp}.json")
            try:
                with open(export_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                print(f"Exportado {data_type} a {export_file}")
            except Exception as e:
                print(f"Error exportando {data_type}: {e}")
        
        # Crear archivo de resumen
        summary_file = os.path.join(export_path, f"summary_{timestamp}.json")
        summary = {
            "export_timestamp": datetime.now().isoformat(),
            "statistics": self.get_statistics(),
            "storage_info": self.get_storage_info()
        }
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"Resumen exportado a {summary_file}")
        return export_path
