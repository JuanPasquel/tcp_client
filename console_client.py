# console_client.py
# Author: Cliente de consola para el servidor de procesos
# Description: Cliente simple de línea de comandos como alternativa a la GUI

import sys
from tcp_client import TCPClient
from history_manager import HistoryManager
import time
import threading

class ConsoleClient:
    """Cliente de consola para interactuar con el servidor de procesos"""
    
    def __init__(self):
        self.client = TCPClient()
        self.history_manager = HistoryManager()
        self.current_session_id = None
        self.running = True
        
        # Configurar callbacks
        self.client.set_response_callback(self.handle_response)
        self.client.set_error_callback(self.handle_error)
        
        self.last_response = None
        self.waiting_for_response = False
    
    def handle_response(self, response: str):
        """Maneja las respuestas del servidor"""
        self.last_response = response
        self.waiting_for_response = False
        print(f"\n[SERVIDOR] {response}")
        
        # Añadir al historial
        if hasattr(self, 'last_command'):
            status = "OK" if not response.startswith("ERROR|") else "ERROR"
            self.history_manager.add_query(self.last_command, response, status)
    
    def handle_error(self, error: str):
        """Maneja errores del cliente"""
        print(f"\n[ERROR] {error}")
        self.waiting_for_response = False
    
    def connect(self, host: str = "localhost", port: int = 12345):
        """Conecta al servidor"""
        print(f"Conectando a {host}:{port}...")
        
        self.client.host = host
        self.client.port = port
        
        success, message = self.client.connect()
        if success:
            self.current_session_id = self.history_manager.start_session(f"{host}:{port}")
            print(f"✓ {message}")
            return True
        else:
            print(f"✗ {message}")
            return False
    
    def disconnect(self):
        """Desconecta del servidor"""
        self.client.disconnect()
        if self.current_session_id:
            self.history_manager.end_session(self.current_session_id)
        print("Desconectado del servidor")
    
    def send_command_sync(self, command: str, timeout: float = 5.0):
        """Envía un comando y espera la respuesta"""
        self.last_command = command
        self.waiting_for_response = True
        self.last_response = None
        
        success = self.client.send_command(command)
        if not success:
            print("Error enviando comando")
            return None
        
        # Esperar respuesta
        start_time = time.time()
        while self.waiting_for_response and (time.time() - start_time) < timeout:
            time.sleep(0.1)
        
        if self.waiting_for_response:
            print("Timeout esperando respuesta del servidor")
            self.waiting_for_response = False
            return None
        
        return self.last_response
    
    def show_help(self):
        """Muestra la ayuda del cliente"""
        help_text = """
COMANDOS DISPONIBLES:
═══════════════════════════════════════════════════════════════════

COMANDOS DEL SERVIDOR:
  crear <nombre> <prioridad>     - Crea un nuevo proceso
  listar                         - Lista todos los procesos
  eliminar <pid>                 - Elimina un proceso por PID
  modificar <pid> <campo> <valor> - Modifica un campo del proceso
  metricas                       - Obtiene métricas actuales del sistema
  historial_cpu [limite]         - Obtiene historial de CPU
  historial_memoria [limite]     - Obtiene historial de memoria
  procesos_reales                - Lista procesos reales del sistema
  info_sistema                   - Información general del sistema
  ayuda                          - Muestra ayuda del servidor

COMANDOS DEL CLIENTE:
  conectar [host] [puerto]       - Conecta al servidor (por defecto localhost:12345)
  desconectar                    - Desconecta del servidor
  historial                      - Muestra el historial de consultas
  limpiar_historial             - Limpia el historial local
  estadisticas                   - Muestra estadísticas de uso
  exportar <archivo>             - Exporta el historial a un archivo
  auto <on/off> [intervalo]      - Actualización automática (por defecto 5s)
  salir                          - Sale de la aplicación

EJEMPLOS:
  crear MiProceso alta
  listar
  eliminar 1
  modificar 2 prioridad media
  conectar 192.168.1.100 12345
  auto on 3
        """
        print(help_text)
    
    def show_history(self, limit: int = 10):
        """Muestra el historial de consultas"""
        queries = self.history_manager.get_queries(limit)
        
        if not queries:
            print("No hay consultas en el historial")
            return
        
        print(f"\nÚLTIMAS {len(queries)} CONSULTAS:")
        print("=" * 60)
        print(f"{'ID':<4} {'Timestamp':<20} {'Comando':<20} {'Estado':<8}")
        print("-" * 60)
        
        for query in queries:
            timestamp = query['timestamp'][:19]  # Solo fecha y hora
            command = query['command'][:18] + "..." if len(query['command']) > 18 else query['command']
            status = query['status']
            
            print(f"{query['id']:<4} {timestamp:<20} {command:<20} {status:<8}")
        
        print("\nUse 'historial detalle <id>' para ver detalles de una consulta específica")
    
    def show_query_detail(self, query_id: int):
        """Muestra el detalle de una consulta específica"""
        query = self.history_manager.get_query_by_id(query_id)
        
        if not query:
            print(f"No se encontró la consulta con ID {query_id}")
            return
        
        print(f"\nDETALLE DE LA CONSULTA {query_id}:")
        print("=" * 50)
        print(f"Timestamp: {query['timestamp']}")
        print(f"Comando: {query['command']}")
        print(f"Estado: {query['status']}")
        print(f"Respuesta:\n{query['response']}")
    
    def show_statistics(self):
        """Muestra estadísticas de uso"""
        stats = self.history_manager.get_statistics()
        
        print("\nESTADÍSTICAS DEL CLIENTE:")
        print("=" * 40)
        print(f"Total de consultas: {stats['total_queries']}")
        print(f"Consultas exitosas: {stats['successful_queries']}")
        print(f"Consultas fallidas: {stats['failed_queries']}")
        print(f"Procesos en cache: {stats['cached_processes']}")
        print(f"Total de sesiones: {stats['total_sessions']}")
        
        if stats['last_query_time']:
            print(f"Última consulta: {stats['last_query_time']}")
        if stats['last_session_time']:
            print(f"Última sesión: {stats['last_session_time']}")
        
        # Mostrar procesos en cache
        cached = self.history_manager.get_cached_processes()
        if cached:
            print(f"\nPROCESOS EN CACHE:")
            print("-" * 30)
            for pid, info in cached.items():
                print(f"PID {pid}: {info}")
    
    def export_history(self, filename: str):
        """Exporta el historial a un archivo"""
        try:
            queries = self.history_manager.get_queries()
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("HISTORIAL DE CONSULTAS - CLIENTE TCP\n")
                f.write("=" * 50 + "\n\n")
                
                for query in queries:
                    f.write(f"ID: {query['id']}\n")
                    f.write(f"Timestamp: {query['timestamp']}\n")
                    f.write(f"Comando: {query['command']}\n")
                    f.write(f"Estado: {query['status']}\n")
                    f.write(f"Respuesta:\n{query['response']}\n")
                    f.write("-" * 40 + "\n\n")
            
            print(f"✓ Historial exportado a '{filename}'")
            
        except Exception as e:
            print(f"✗ Error exportando historial: {e}")
    
    def auto_refresh_loop(self, interval: int):
        """Loop para actualización automática"""
        while getattr(self, 'auto_refresh_active', False):
            if self.client.is_connected():
                print(f"\n[AUTO-REFRESH] Actualizando lista de procesos...")
                self.send_command_sync("LISTAR")
            
            for _ in range(interval * 10):  # Dormir en intervalos de 0.1s para poder interrumpir
                if not getattr(self, 'auto_refresh_active', False):
                    break
                time.sleep(0.1)
    
    def start_auto_refresh(self, interval: int = 5):
        """Inicia la actualización automática"""
        if not self.client.is_connected():
            print("Error: No hay conexión con el servidor")
            return
        
        self.auto_refresh_active = True
        self.auto_refresh_thread = threading.Thread(
            target=self.auto_refresh_loop, 
            args=(interval,), 
            daemon=True
        )
        self.auto_refresh_thread.start()
        print(f"✓ Actualización automática activada (cada {interval}s)")
    
    def stop_auto_refresh(self):
        """Detiene la actualización automática"""
        self.auto_refresh_active = False
        print("✓ Actualización automática desactivada")
    
    def run(self):
        """Ejecuta el cliente de consola"""
        print("=== CLIENTE TCP PARA SERVIDOR DE PROCESOS ===")
        print("Escriba 'ayuda_cliente' para ver los comandos disponibles")
        print("Escriba 'conectar' para conectarse al servidor por defecto")
        print()
        
        while self.running:
            try:
                # Mostrar prompt
                status = "CONECTADO" if self.client.is_connected() else "DESCONECTADO"
                user_input = input(f"[{status}] > ").strip()
                
                if not user_input:
                    continue
                
                parts = user_input.split()
                command = parts[0].lower()
                
                # Comandos del cliente
                if command == "ayuda_cliente" or command == "help":
                    self.show_help()
                
                elif command == "conectar":
                    host = parts[1] if len(parts) > 1 else "localhost"
                    port = int(parts[2]) if len(parts) > 2 else 12345
                    self.connect(host, port)
                
                elif command == "desconectar":
                    self.disconnect()
                
                elif command == "historial":
                    if len(parts) > 1 and parts[1] == "detalle":
                        if len(parts) > 2:
                            try:
                                query_id = int(parts[2])
                                self.show_query_detail(query_id)
                            except ValueError:
                                print("ID de consulta inválido")
                        else:
                            print("Uso: historial detalle <id>")
                    else:
                        limit = int(parts[1]) if len(parts) > 1 else 10
                        self.show_history(limit)
                
                elif command == "limpiar_historial":
                    self.history_manager.clear_queries()
                    print("✓ Historial limpiado")
                
                elif command == "estadisticas":
                    self.show_statistics()
                
                elif command == "exportar":
                    if len(parts) > 1:
                        self.export_history(parts[1])
                    else:
                        print("Uso: exportar <nombre_archivo>")
                
                elif command == "auto":
                    if len(parts) > 1:
                        if parts[1].lower() == "on":
                            interval = int(parts[2]) if len(parts) > 2 else 5
                            self.start_auto_refresh(interval)
                        elif parts[1].lower() == "off":
                            self.stop_auto_refresh()
                        else:
                            print("Uso: auto <on|off> [intervalo_segundos]")
                    else:
                        print("Uso: auto <on|off> [intervalo_segundos]")
                
                elif command == "salir" or command == "exit":
                    self.running = False
                
                # Comandos del servidor
                elif command in ["crear", "listar", "eliminar", "modificar", "ayuda", 
                               "metricas", "historial_cpu", "historial_memoria", "historial_disco",
                               "historial_red", "procesos_reales", "info_sistema", "todas_metricas"]:
                    if not self.client.is_connected():
                        print("Error: No hay conexión con el servidor")
                        print("Use 'conectar' para establecer conexión")
                        continue
                    
                    # Construir comando del servidor
                    if command == "crear":
                        if len(parts) != 3:
                            print("Uso: crear <nombre> <prioridad>")
                            continue
                        server_command = f"CREAR|{parts[1]}|{parts[2]}"
                    
                    elif command == "listar":
                        server_command = "LISTAR"
                    
                    elif command == "eliminar":
                        if len(parts) != 2:
                            print("Uso: eliminar <pid>")
                            continue
                        server_command = f"ELIMINAR|{parts[1]}"
                    
                    elif command == "modificar":
                        if len(parts) != 4:
                            print("Uso: modificar <pid> <campo> <valor>")
                            continue
                        server_command = f"MODIFICAR|{parts[1]}|{parts[2]}|{parts[3]}"
                    
                    elif command == "ayuda":
                        server_command = "AYUDA"
                    
                    elif command == "metricas":
                        server_command = "METRICAS"
                    
                    elif command == "historial_cpu":
                        limite = parts[1] if len(parts) > 1 else "30"
                        server_command = f"HISTORIAL_CPU|{limite}"
                    
                    elif command == "historial_memoria":
                        limite = parts[1] if len(parts) > 1 else "30"
                        server_command = f"HISTORIAL_MEMORIA|{limite}"
                    
                    elif command == "historial_disco":
                        limite = parts[1] if len(parts) > 1 else "30"
                        server_command = f"HISTORIAL_DISCO|{limite}"
                    
                    elif command == "historial_red":
                        limite = parts[1] if len(parts) > 1 else "30"
                        server_command = f"HISTORIAL_RED|{limite}"
                    
                    elif command == "procesos_reales":
                        server_command = "PROCESOS_REALES"
                    
                    elif command == "info_sistema":
                        server_command = "INFO_SISTEMA"
                    
                    elif command == "todas_metricas":
                        server_command = "TODAS_METRICAS"
                    
                    # Enviar comando al servidor
                    self.send_command_sync(server_command)
                
                else:
                    print(f"Comando desconocido: '{command}'")
                    print("Use 'ayuda_cliente' para ver los comandos disponibles")
            
            except KeyboardInterrupt:
                print("\n\nInterrumpido por el usuario")
                self.running = False
            
            except Exception as e:
                print(f"Error: {e}")
        
        # Limpiar al salir
        if hasattr(self, 'auto_refresh_active'):
            self.stop_auto_refresh()
        
        if self.client.is_connected():
            self.disconnect()
        
        print("¡Hasta luego!")

def main():
    """Función principal para el cliente de consola"""
    client = ConsoleClient()
    client.run()

if __name__ == "__main__":
    main()
