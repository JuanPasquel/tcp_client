# process_monitor_ui.py
# Author: Interfaz de usuario para monitoreo de procesos
# Description: Interfaz visual similar al administrador de recursos de Windows

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
import json
from datetime import datetime
from tcp_client import TCPClient
from history_manager import HistoryManager

# Importar visualizador de métricas (opcional)
try:
    from metrics_visualizer import MetricsVisualizer
    METRICS_AVAILABLE = True
except ImportError:
    METRICS_AVAILABLE = False
    print("Advertencia: matplotlib no disponible. Las gráficas estarán deshabilitadas.")

class ProcessMonitorUI:
    """Interfaz gráfica para el monitor de procesos"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Monitor de Procesos - Cliente TCP")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Inicializar componentes
        self.client = TCPClient()
        self.history_manager = HistoryManager()
        self.current_session_id = None
        self.auto_refresh = False
        self.refresh_interval = 5  # segundos
        
        # Variables para datos y estado
        self.current_processes = {}
        self.server_connected = False
        self.metrics_visualizer = None
        
        # Configurar callbacks del cliente
        self.client.set_response_callback(self.handle_server_response)
        self.client.set_error_callback(self.handle_client_error)
        
        # Crear interfaz
        self.setup_ui()
        
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        
        # Barra de herramientas superior
        self.create_toolbar()
        
        # Panel principal con pestañas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Pestaña de procesos
        self.create_processes_tab()
        
        # Pestaña de historial
        self.create_history_tab()
        
        # Pestaña de estadísticas
        self.create_statistics_tab()
        
        # Pestaña de métricas en tiempo real (si está disponible)
        if METRICS_AVAILABLE:
            self.create_metrics_tab()
        
        # Barra de estado
        self.create_status_bar()
        
        # Actualizar estado inicial
        self.update_connection_status()
    
    def create_toolbar(self):
        """Crea la barra de herramientas"""
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill=tk.X, padx=5, pady=2)
        
        # Conexión
        ttk.Label(toolbar, text="Servidor:").pack(side=tk.LEFT, padx=2)
        self.host_entry = ttk.Entry(toolbar, width=15)
        self.host_entry.insert(0, "localhost")
        self.host_entry.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(toolbar, text="Puerto:").pack(side=tk.LEFT, padx=2)
        self.port_entry = ttk.Entry(toolbar, width=8)
        self.port_entry.insert(0, "12345")
        self.port_entry.pack(side=tk.LEFT, padx=2)
        
        self.connect_btn = ttk.Button(toolbar, text="Conectar", command=self.toggle_connection)
        self.connect_btn.pack(side=tk.LEFT, padx=5)
        
        # Separador
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Actualización automática
        self.auto_refresh_var = tk.BooleanVar()
        self.auto_refresh_check = ttk.Checkbutton(
            toolbar, text="Actualización automática", 
            variable=self.auto_refresh_var, command=self.toggle_auto_refresh
        )
        self.auto_refresh_check.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(toolbar, text="Intervalo (s):").pack(side=tk.LEFT, padx=2)
        self.interval_spin = ttk.Spinbox(toolbar, from_=1, to=60, width=5, 
                                        value=self.refresh_interval, command=self.update_refresh_interval)
        self.interval_spin.pack(side=tk.LEFT, padx=2)
        
        # Botón de actualización manual
        self.refresh_btn = ttk.Button(toolbar, text="Actualizar", command=self.refresh_processes)
        self.refresh_btn.pack(side=tk.LEFT, padx=5)
    
    def create_processes_tab(self):
        """Crea la pestaña de procesos"""
        processes_frame = ttk.Frame(self.notebook)
        self.notebook.add(processes_frame, text="Procesos")
        
        # Panel de control de procesos
        control_frame = ttk.LabelFrame(processes_frame, text="Control de Procesos")
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Crear proceso
        create_frame = ttk.Frame(control_frame)
        create_frame.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(create_frame, text="Nombre:").pack(side=tk.LEFT)
        self.process_name_entry = ttk.Entry(create_frame, width=20)
        self.process_name_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(create_frame, text="Prioridad:").pack(side=tk.LEFT, padx=(10, 0))
        self.priority_combo = ttk.Combobox(create_frame, values=["alta", "media", "baja"], width=10)
        self.priority_combo.set("media")
        self.priority_combo.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(create_frame, text="Crear Proceso", command=self.create_process).pack(side=tk.LEFT, padx=5)
        
        # Lista de procesos (estilo administrador de recursos)
        list_frame = ttk.LabelFrame(processes_frame, text="Procesos Activos")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Treeview para mostrar procesos
        columns = ("PID", "Nombre", "Prioridad", "Estado", "Última actualización")
        self.process_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # Configurar columnas
        for col in columns:
            self.process_tree.heading(col, text=col)
            if col == "PID":
                self.process_tree.column(col, width=80, minwidth=50)
            elif col == "Nombre":
                self.process_tree.column(col, width=200, minwidth=100)
            elif col == "Prioridad":
                self.process_tree.column(col, width=100, minwidth=80)
            elif col == "Estado":
                self.process_tree.column(col, width=100, minwidth=80)
            else:
                self.process_tree.column(col, width=150, minwidth=100)
        
        # Scrollbars para el treeview
        v_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        h_scrollbar = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.process_tree.xview)
        self.process_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview y scrollbars
        self.process_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Menú contextual para procesos
        self.create_process_context_menu()
        
        # Panel de detalles del proceso seleccionado
        details_frame = ttk.LabelFrame(processes_frame, text="Detalles del Proceso")
        details_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.process_details = scrolledtext.ScrolledText(details_frame, height=4)
        self.process_details.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Bind eventos
        self.process_tree.bind("<Button-3>", self.show_process_context_menu)
        self.process_tree.bind("<<TreeviewSelect>>", self.on_process_select)
    
    def create_process_context_menu(self):
        """Crea el menú contextual para procesos"""
        self.process_context_menu = tk.Menu(self.root, tearoff=0)
        self.process_context_menu.add_command(label="Eliminar Proceso", command=self.delete_selected_process)
        self.process_context_menu.add_command(label="Modificar Proceso", command=self.modify_selected_process)
        self.process_context_menu.add_separator()
        self.process_context_menu.add_command(label="Actualizar Lista", command=self.refresh_processes)
    
    def create_history_tab(self):
        """Crea la pestaña de historial"""
        history_frame = ttk.Frame(self.notebook)
        self.notebook.add(history_frame, text="Historial")
        
        # Panel de control de historial
        control_frame = ttk.LabelFrame(history_frame, text="Control de Historial")
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(control_frame, text="Actualizar Historial", command=self.refresh_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Limpiar Historial", command=self.clear_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Exportar Historial", command=self.export_history).pack(side=tk.LEFT, padx=5)
        
        # Lista de consultas
        list_frame = ttk.LabelFrame(history_frame, text="Historial de Consultas")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Treeview para historial
        columns = ("ID", "Timestamp", "Comando", "Estado", "Respuesta")
        self.history_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        # Configurar columnas del historial
        for col in columns:
            self.history_tree.heading(col, text=col)
            if col == "ID":
                self.history_tree.column(col, width=50, minwidth=30)
            elif col == "Timestamp":
                self.history_tree.column(col, width=150, minwidth=100)
            elif col == "Comando":
                self.history_tree.column(col, width=200, minwidth=100)
            elif col == "Estado":
                self.history_tree.column(col, width=80, minwidth=50)
            else:
                self.history_tree.column(col, width=300, minwidth=150)
        
        # Scrollbars para historial
        h_scrollbar2 = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=h_scrollbar2.set)
        
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        h_scrollbar2.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Detalles de consulta seleccionada
        details_frame = ttk.LabelFrame(history_frame, text="Detalles de la Consulta")
        details_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.query_details = scrolledtext.ScrolledText(details_frame, height=6)
        self.query_details.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Bind eventos
        self.history_tree.bind("<<TreeviewSelect>>", self.on_query_select)
    
    def create_statistics_tab(self):
        """Crea la pestaña de estadísticas"""
        stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(stats_frame, text="Estadísticas")
        
        # Panel de estadísticas generales
        general_frame = ttk.LabelFrame(stats_frame, text="Estadísticas Generales")
        general_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.stats_text = scrolledtext.ScrolledText(general_frame, height=15)
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Botón para actualizar estadísticas
        ttk.Button(stats_frame, text="Actualizar Estadísticas", command=self.update_statistics).pack(pady=5)
    
    def create_metrics_tab(self):
        """Crea la pestaña de métricas en tiempo real"""
        metrics_frame = ttk.Frame(self.notebook)
        self.notebook.add(metrics_frame, text="Métricas del Sistema")
        
        # Inicializar visualizador de métricas
        self.metrics_visualizer = MetricsVisualizer(metrics_frame, self.client)
    
    def create_status_bar(self):
        """Crea la barra de estado"""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = ttk.Label(self.status_bar, text="Desconectado")
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        self.connection_indicator = ttk.Label(self.status_bar, text="●", foreground="red")
        self.connection_indicator.pack(side=tk.LEFT)
        
        # Información adicional en la barra de estado
        self.info_label = ttk.Label(self.status_bar, text="")
        self.info_label.pack(side=tk.RIGHT, padx=5)
    
    def toggle_connection(self):
        """Alterna la conexión con el servidor"""
        if not self.server_connected:
            # Conectar
            host = self.host_entry.get().strip()
            try:
                port = int(self.port_entry.get().strip())
            except ValueError:
                messagebox.showerror("Error", "Puerto inválido")
                return
            
            self.client.host = host
            self.client.port = port
            
            success, message = self.client.connect()
            if success:
                self.server_connected = True
                self.current_session_id = self.history_manager.start_session(f"{host}:{port}")
                messagebox.showinfo("Conexión", message)
                self.refresh_processes()  # Obtener procesos iniciales
            else:
                messagebox.showerror("Error de Conexión", message)
        else:
            # Desconectar
            self.client.disconnect()
            self.server_connected = False
            if self.current_session_id:
                self.history_manager.end_session(self.current_session_id)
            messagebox.showinfo("Desconexión", "Desconectado del servidor")
        
        self.update_connection_status()
    
    def update_connection_status(self):
        """Actualiza el estado de la conexión en la UI"""
        if self.server_connected:
            self.status_label.config(text=f"Conectado a {self.client.host}:{self.client.port}")
            self.connection_indicator.config(foreground="green")
            self.connect_btn.config(text="Desconectar")
            self.refresh_btn.config(state="normal")
        else:
            self.status_label.config(text="Desconectado")
            self.connection_indicator.config(foreground="red")
            self.connect_btn.config(text="Conectar")
            self.refresh_btn.config(state="disabled")
    
    def handle_server_response(self, response: str):
        """Maneja las respuestas del servidor"""
        # Ejecutar en el hilo principal de la UI
        self.root.after(0, self._process_server_response, response)
    
    def _process_server_response(self, response: str):
        """Procesa la respuesta del servidor (ejecutado en hilo principal)"""
        try:
            # Parsear respuesta según protocolo
            if response.startswith("OK|"):
                status, message = response.split("|", 1)
                self.show_status_message(f"✓ {message}", "success")
                
            elif response.startswith("ERROR|"):
                status, message = response.split("|", 1)
                self.show_status_message(f"✗ {message}", "error")
                
            elif response.startswith("DATOS|"):
                status, data = response.split("|", 1)
                self.handle_data_response(data)
                self.show_status_message("Datos recibidos", "success")
                
            elif response.startswith("SALIR|"):
                self.server_connected = False
                self.update_connection_status()
                
            # Añadir al historial
            if hasattr(self, 'last_command'):
                query_status = "OK" if not response.startswith("ERROR|") else "ERROR"
                self.history_manager.add_query(self.last_command, response, query_status)
                self.refresh_history()
                
        except Exception as e:
            self.show_status_message(f"Error procesando respuesta: {str(e)}", "error")
    
    def handle_data_response(self, data: str):
        """Maneja respuestas con datos del servidor"""
        try:
            # Verificar si es una respuesta JSON (métricas)
            if data.startswith('{') and data.endswith('}'):
                # Es JSON, probablemente métricas
                metrics = json.loads(data)
                if 'cpu_percent' in metrics:
                    # Son métricas del sistema
                    if self.metrics_visualizer:
                        self.metrics_visualizer.process_metrics_data(data)
                    return
            
            # Procesar como datos de procesos normales
            if "nombre" in data or "prioridad" in data or "estado" in data:
                # Es una lista de procesos
                self.update_process_list(data)
                self.history_manager.update_process_cache(data)
            else:
                # Otros tipos de datos
                self.process_details.delete(1.0, tk.END)
                self.process_details.insert(tk.END, data)
                
        except json.JSONDecodeError:
            # No es JSON, procesar como texto normal
            if "nombre" in data or "prioridad" in data or "estado" in data:
                self.update_process_list(data)
                self.history_manager.update_process_cache(data)
            else:
                self.process_details.delete(1.0, tk.END)
                self.process_details.insert(tk.END, data)
        except Exception as e:
            print(f"Error procesando respuesta: {e}")
            self.process_details.delete(1.0, tk.END)
            self.process_details.insert(tk.END, data)
    
    def handle_client_error(self, error: str):
        """Maneja errores del cliente"""
        self.root.after(0, self._process_client_error, error)
    
    def _process_client_error(self, error: str):
        """Procesa errores del cliente (ejecutado en hilo principal)"""
        self.show_status_message(f"Error: {error}", "error")
        if "desconectado" in error.lower():
            self.server_connected = False
            self.update_connection_status()
    
    def show_status_message(self, message: str, msg_type: str = "info"):
        """Muestra un mensaje en la barra de estado"""
        color = {
            "success": "green",
            "error": "red",
            "warning": "orange",
            "info": "black"
        }.get(msg_type, "black")
        
        self.info_label.config(text=message, foreground=color)
        
        # Limpiar mensaje después de 5 segundos
        self.root.after(5000, lambda: self.info_label.config(text=""))
    
    def create_process(self):
        """Crea un nuevo proceso"""
        if not self.server_connected:
            messagebox.showwarning("Advertencia", "No hay conexión con el servidor")
            return
        
        name = self.process_name_entry.get().strip()
        priority = self.priority_combo.get().strip()
        
        if not name:
            messagebox.showwarning("Advertencia", "El nombre del proceso es obligatorio")
            return
        
        command = f"CREAR|{name}|{priority}"
        self.last_command = command
        success = self.client.send_command(command)
        
        if success:
            self.process_name_entry.delete(0, tk.END)
            # La respuesta se manejará en handle_server_response
        else:
            messagebox.showerror("Error", "No se pudo enviar el comando")
    
    def refresh_processes(self):
        """Actualiza la lista de procesos"""
        if not self.server_connected:
            return
        
        command = "LISTAR"
        self.last_command = command
        self.client.send_command(command)
    
    def update_process_list(self, data: str):
        """Actualiza la vista de lista de procesos"""
        # Limpiar lista actual
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        # Parsear y añadir procesos
        if data == "Sin procesos.":
            return
        
        for line in data.split('\n'):
            if ':' in line:
                try:
                    pid, info = line.split(':', 1)
                    pid = pid.strip()
                    
                    # Parsear información del proceso
                    process_info = eval(info.strip())
                    name = process_info.get('nombre', 'N/A')
                    priority = process_info.get('prioridad', 'N/A')
                    status = process_info.get('estado', 'N/A')
                    
                    # Obtener timestamp del cache
                    cached_process = self.history_manager.get_process_by_id(pid)
                    last_seen = "Ahora"
                    if cached_process and 'last_seen' in cached_process:
                        try:
                            last_seen_dt = datetime.fromisoformat(cached_process['last_seen'])
                            last_seen = last_seen_dt.strftime("%H:%M:%S")
                        except:
                            last_seen = "N/A"
                    
                    # Insertar en el treeview
                    self.process_tree.insert("", tk.END, values=(pid, name, priority, status, last_seen))
                    
                except Exception as e:
                    print(f"Error parseando proceso: {e}")
                    continue
    
    def on_process_select(self, event):
        """Maneja la selección de un proceso"""
        selection = self.process_tree.selection()
        if selection:
            item = self.process_tree.item(selection[0])
            values = item['values']
            
            details = f"PID: {values[0]}\nNombre: {values[1]}\nPrioridad: {values[2]}\nEstado: {values[3]}\nÚltima actualización: {values[4]}"
            
            self.process_details.delete(1.0, tk.END)
            self.process_details.insert(tk.END, details)
    
    def show_process_context_menu(self, event):
        """Muestra el menú contextual para procesos"""
        # Seleccionar el item bajo el cursor
        item = self.process_tree.identify_row(event.y)
        if item:
            self.process_tree.selection_set(item)
            self.process_context_menu.post(event.x_root, event.y_root)
    
    def delete_selected_process(self):
        """Elimina el proceso seleccionado"""
        selection = self.process_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un proceso para eliminar")
            return
        
        if not self.server_connected:
            messagebox.showwarning("Advertencia", "No hay conexión con el servidor")
            return
        
        item = self.process_tree.item(selection[0])
        pid = item['values'][0]
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar el proceso {pid}?"):
            command = f"ELIMINAR|{pid}"
            self.last_command = command
            self.client.send_command(command)
    
    def modify_selected_process(self):
        """Modifica el proceso seleccionado"""
        selection = self.process_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un proceso para modificar")
            return
        
        if not self.server_connected:
            messagebox.showwarning("Advertencia", "No hay conexión con el servidor")
            return
        
        item = self.process_tree.item(selection[0])
        pid = item['values'][0]
        
        # Ventana de diálogo para modificación
        self.show_modify_dialog(pid)
    
    def show_modify_dialog(self, pid: str):
        """Muestra diálogo para modificar proceso"""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Modificar Proceso {pid}")
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        
        # Campo
        ttk.Label(dialog, text="Campo a modificar:").pack(pady=5)
        field_combo = ttk.Combobox(dialog, values=["nombre", "prioridad", "estado"])
        field_combo.pack(pady=5)
        
        # Valor
        ttk.Label(dialog, text="Nuevo valor:").pack(pady=5)
        value_entry = ttk.Entry(dialog, width=30)
        value_entry.pack(pady=5)
        
        # Botones
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)
        
        def apply_modification():
            field = field_combo.get().strip()
            value = value_entry.get().strip()
            
            if not field or not value:
                messagebox.showwarning("Advertencia", "Complete todos los campos")
                return
            
            command = f"MODIFICAR|{pid}|{field}|{value}"
            self.last_command = command
            self.client.send_command(command)
            dialog.destroy()
        
        ttk.Button(button_frame, text="Aplicar", command=apply_modification).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def toggle_auto_refresh(self):
        """Activa/desactiva la actualización automática"""
        self.auto_refresh = self.auto_refresh_var.get()
        if self.auto_refresh:
            self.start_auto_refresh()
        else:
            self.stop_auto_refresh()
    
    def start_auto_refresh(self):
        """Inicia la actualización automática"""
        if self.auto_refresh and self.server_connected:
            self.refresh_processes()
            self.root.after(self.refresh_interval * 1000, self.start_auto_refresh)
    
    def stop_auto_refresh(self):
        """Detiene la actualización automática"""
        # El método after se detiene automáticamente cuando auto_refresh es False
        pass
    
    def update_refresh_interval(self):
        """Actualiza el intervalo de actualización"""
        try:
            self.refresh_interval = int(self.interval_spin.get())
        except ValueError:
            self.refresh_interval = 5
    
    def refresh_history(self):
        """Actualiza la vista del historial"""
        # Limpiar lista actual
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Obtener y mostrar consultas
        queries = self.history_manager.get_queries()
        for query in queries:
            timestamp = query.get('timestamp', 'N/A')
            try:
                # Formatear timestamp
                dt = datetime.fromisoformat(timestamp)
                formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                formatted_time = timestamp
            
            # Truncar respuesta para mostrar
            response = query.get('response', '')
            if len(response) > 50:
                response = response[:47] + "..."
            
            self.history_tree.insert("", tk.END, values=(
                query.get('id', ''),
                formatted_time,
                query.get('command', ''),
                query.get('status', ''),
                response
            ))
    
    def on_query_select(self, event):
        """Maneja la selección de una consulta del historial"""
        selection = self.history_tree.selection()
        if selection:
            item = self.history_tree.item(selection[0])
            query_id = item['values'][0]
            
            # Obtener detalles completos de la consulta
            query = self.history_manager.get_query_by_id(int(query_id))
            if query:
                details = f"ID: {query['id']}\n"
                details += f"Timestamp: {query['timestamp']}\n"
                details += f"Comando: {query['command']}\n"
                details += f"Estado: {query['status']}\n\n"
                details += f"Respuesta:\n{query['response']}"
                
                self.query_details.delete(1.0, tk.END)
                self.query_details.insert(tk.END, details)
    
    def clear_history(self):
        """Limpia todo el historial"""
        if messagebox.askyesno("Confirmar", "¿Eliminar todo el historial de consultas?"):
            self.history_manager.clear_queries()
            self.refresh_history()
            self.query_details.delete(1.0, tk.END)
            messagebox.showinfo("Información", "Historial eliminado")
    
    def export_history(self):
        """Exporta el historial a un archivo"""
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        
        if filename:
            try:
                queries = self.history_manager.get_queries()
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("HISTORIAL DE CONSULTAS\n")
                    f.write("=" * 50 + "\n\n")
                    
                    for query in queries:
                        f.write(f"ID: {query['id']}\n")
                        f.write(f"Timestamp: {query['timestamp']}\n")
                        f.write(f"Comando: {query['command']}\n")
                        f.write(f"Estado: {query['status']}\n")
                        f.write(f"Respuesta: {query['response']}\n")
                        f.write("-" * 30 + "\n\n")
                
                messagebox.showinfo("Éxito", f"Historial exportado a {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Error exportando historial: {str(e)}")
    
    def update_statistics(self):
        """Actualiza las estadísticas"""
        stats = self.history_manager.get_statistics()
        
        stats_text = "ESTADÍSTICAS DEL MONITOR DE PROCESOS\n"
        stats_text += "=" * 50 + "\n\n"
        
        stats_text += f"Total de consultas realizadas: {stats['total_queries']}\n"
        stats_text += f"Consultas exitosas: {stats['successful_queries']}\n"
        stats_text += f"Consultas fallidas: {stats['failed_queries']}\n"
        stats_text += f"Procesos en cache: {stats['cached_processes']}\n"
        stats_text += f"Total de sesiones: {stats['total_sessions']}\n\n"
        
        if stats['last_query_time']:
            stats_text += f"Última consulta: {stats['last_query_time']}\n"
        if stats['last_session_time']:
            stats_text += f"Última sesión: {stats['last_session_time']}\n"
        
        stats_text += "\nPROCESOS EN CACHE:\n"
        stats_text += "-" * 30 + "\n"
        
        cached_processes = self.history_manager.get_cached_processes()
        for pid, process_info in cached_processes.items():
            stats_text += f"PID {pid}: {process_info}\n"
        
        stats_text += "\nSESIONES RECIENTES:\n"
        stats_text += "-" * 30 + "\n"
        
        sessions = self.history_manager.get_sessions()
        for session in sessions[-5:]:  # Últimas 5 sesiones
            stats_text += f"Sesión {session['id']}: {session['start_time']} - "
            stats_text += f"{session.get('end_time', 'En curso')} "
            stats_text += f"({session.get('queries_count', 0)} consultas)\n"
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, stats_text)
    
    def run(self):
        """Ejecuta la aplicación"""
        # Actualizar estadísticas iniciales
        self.update_statistics()
        self.refresh_history()
        
        # Configurar evento de cierre
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Iniciar loop principal
        self.root.mainloop()
    
    def on_closing(self):
        """Maneja el cierre de la aplicación"""
        if self.server_connected:
            self.client.disconnect()
            if self.current_session_id:
                self.history_manager.end_session(self.current_session_id)
        
        self.root.destroy()

if __name__ == "__main__":
    app = ProcessMonitorUI()
    app.run()
