# metrics_visualizer.py
# Author: Visualizador de métricas del sistema
# Description: Módulo para crear gráficas en tiempo real de las métricas del sistema

import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import matplotlib.dates as mdates
from collections import deque
import json
from datetime import datetime
import threading

class MetricsVisualizer:
    """Visualizador de métricas del sistema en tiempo real"""
    
    def __init__(self, parent_frame, tcp_client, history_manager=None):
        self.parent_frame = parent_frame
        self.tcp_client = tcp_client
        self.history_manager = history_manager
        
        # Datos para las gráficas
        self.cpu_data = deque(maxlen=100)
        self.memory_data = deque(maxlen=100)
        self.disk_data = deque(maxlen=100)
        self.network_data = deque(maxlen=100)
        
        # Variables de control
        self.monitoring = False
        self.update_interval = 2000  # 2 segundos
        
        # Cargar datos históricos si están disponibles
        self.load_historical_data()
        
        # Crear interfaz
        self.setup_ui()
        
        # Configurar gráficas
        self.setup_plots()
    
    def load_historical_data(self):
        """Carga datos históricos del history_manager si está disponible"""
        if not self.history_manager:
            return
        
        try:
            # Cargar datos de CPU
            cpu_history = self.history_manager.get_metrics_history("cpu", 100)
            for data_point in cpu_history:
                if "value" in data_point and "timestamp" in data_point:
                    self.cpu_data.append({
                        'time': datetime.fromisoformat(data_point["timestamp"]),
                        'value': data_point["value"]
                    })
            
            # Cargar datos de memoria
            memory_history = self.history_manager.get_metrics_history("memory", 100)
            for data_point in memory_history:
                if "value" in data_point and "timestamp" in data_point:
                    self.memory_data.append({
                        'time': datetime.fromisoformat(data_point["timestamp"]),
                        'value': data_point["value"]
                    })
            
            # Cargar datos de disco
            disk_history = self.history_manager.get_metrics_history("disk", 100)
            for data_point in disk_history:
                if "value" in data_point and "timestamp" in data_point:
                    self.disk_data.append({
                        'time': datetime.fromisoformat(data_point["timestamp"]),
                        'value': data_point["value"]
                    })
            
            # Cargar datos de red
            network_history = self.history_manager.get_metrics_history("network", 100)
            for data_point in network_history:
                if "sent" in data_point and "recv" in data_point and "timestamp" in data_point:
                    self.network_data.append({
                        'time': datetime.fromisoformat(data_point["timestamp"]),
                        'sent': data_point["sent"],
                        'recv': data_point["recv"]
                    })
            
            print(f"Cargados datos históricos: CPU({len(self.cpu_data)}), "
                  f"Memoria({len(self.memory_data)}), Disco({len(self.disk_data)}), "
                  f"Red({len(self.network_data)})")
            
        except Exception as e:
            print(f"Error cargando datos históricos: {e}")
    
    def save_metrics_to_history(self, cpu_val, memory_val, disk_val, network_data):
        """Guarda las métricas actuales en el historial"""
        if not self.history_manager:
            return
        
        try:
            # Guardar CPU
            self.history_manager.add_metrics_data("cpu", {"value": cpu_val})
            
            # Guardar memoria
            self.history_manager.add_metrics_data("memory", {"value": memory_val})
            
            # Guardar disco
            self.history_manager.add_metrics_data("disk", {"value": disk_val})
            
            # Guardar red
            self.history_manager.add_metrics_data("network", {
                "sent": network_data.get("bytes_sent", 0),
                "recv": network_data.get("bytes_recv", 0)
            })
            
        except Exception as e:
            print(f"Error guardando métricas en historial: {e}")
    
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        
        # Frame principal para métricas
        main_frame = ttk.Frame(self.parent_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Panel de control
        control_frame = ttk.LabelFrame(main_frame, text="Control de Monitoreo")
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.start_btn = ttk.Button(control_frame, text="Iniciar Monitoreo", command=self.start_monitoring)
        self.start_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.stop_btn = ttk.Button(control_frame, text="Detener Monitoreo", command=self.stop_monitoring, state="disabled")
        self.stop_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        ttk.Label(control_frame, text="Intervalo (s):").pack(side=tk.LEFT, padx=5)
        self.interval_var = tk.StringVar(value="2")
        interval_spin = ttk.Spinbox(control_frame, from_=1, to=30, textvariable=self.interval_var, width=5)
        interval_spin.pack(side=tk.LEFT, padx=5)
        
        self.clear_btn = ttk.Button(control_frame, text="Limpiar Datos", command=self.clear_data)
        self.clear_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Status label
        self.status_label = ttk.Label(control_frame, text="Detenido", foreground="red")
        self.status_label.pack(side=tk.RIGHT, padx=5)
        
        # Notebook para las gráficas
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Frames para cada gráfica
        self.cpu_frame = ttk.Frame(self.notebook)
        self.memory_frame = ttk.Frame(self.notebook)
        self.disk_frame = ttk.Frame(self.notebook)
        self.network_frame = ttk.Frame(self.notebook)
        self.overview_frame = ttk.Frame(self.notebook)
        
        self.notebook.add(self.cpu_frame, text="CPU")
        self.notebook.add(self.memory_frame, text="Memoria")
        self.notebook.add(self.disk_frame, text="Disco")
        self.notebook.add(self.network_frame, text="Red")
        self.notebook.add(self.overview_frame, text="Resumen")
    
    def setup_plots(self):
        """Configura las gráficas de matplotlib"""
        
        # Estilo
        plt.style.use('seaborn-v0_8' if 'seaborn-v0_8' in plt.style.available else 'default')
        
        # Gráfica de CPU
        self.cpu_fig, self.cpu_ax = plt.subplots(figsize=(10, 4))
        self.cpu_ax.set_title("Uso de CPU (%)")
        self.cpu_ax.set_ylabel("Porcentaje")
        self.cpu_ax.set_ylim(0, 100)
        self.cpu_ax.grid(True, alpha=0.3)
        
        self.cpu_canvas = FigureCanvasTkAgg(self.cpu_fig, self.cpu_frame)
        self.cpu_canvas.draw()
        self.cpu_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Gráfica de Memoria
        self.memory_fig, self.memory_ax = plt.subplots(figsize=(10, 4))
        self.memory_ax.set_title("Uso de Memoria (%)")
        self.memory_ax.set_ylabel("Porcentaje")
        self.memory_ax.set_ylim(0, 100)
        self.memory_ax.grid(True, alpha=0.3)
        
        self.memory_canvas = FigureCanvasTkAgg(self.memory_fig, self.memory_frame)
        self.memory_canvas.draw()
        self.memory_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Gráfica de Disco
        self.disk_fig, self.disk_ax = plt.subplots(figsize=(10, 4))
        self.disk_ax.set_title("Uso de Disco (%)")
        self.disk_ax.set_ylabel("Porcentaje")
        self.disk_ax.set_ylim(0, 100)
        self.disk_ax.grid(True, alpha=0.3)
        
        self.disk_canvas = FigureCanvasTkAgg(self.disk_fig, self.disk_frame)
        self.disk_canvas.draw()
        self.disk_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Gráfica de Red
        self.network_fig, (self.net_ax1, self.net_ax2) = plt.subplots(2, 1, figsize=(10, 6))
        self.net_ax1.set_title("Tráfico de Red - Enviado (bytes/s)")
        self.net_ax1.set_ylabel("Bytes/s")
        self.net_ax1.grid(True, alpha=0.3)
        
        self.net_ax2.set_title("Tráfico de Red - Recibido (bytes/s)")
        self.net_ax2.set_ylabel("Bytes/s")
        self.net_ax2.grid(True, alpha=0.3)
        
        self.network_canvas = FigureCanvasTkAgg(self.network_fig, self.network_frame)
        self.network_canvas.draw()
        self.network_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Gráfica de resumen (4 subplots)
        self.overview_fig, ((self.ov_cpu, self.ov_mem), (self.ov_disk, self.ov_net)) = plt.subplots(2, 2, figsize=(12, 8))
        
        self.ov_cpu.set_title("CPU", fontsize=10)
        self.ov_cpu.set_ylim(0, 100)
        self.ov_cpu.grid(True, alpha=0.3)
        
        self.ov_mem.set_title("Memoria", fontsize=10)
        self.ov_mem.set_ylim(0, 100)
        self.ov_mem.grid(True, alpha=0.3)
        
        self.ov_disk.set_title("Disco", fontsize=10)
        self.ov_disk.set_ylim(0, 100)
        self.ov_disk.grid(True, alpha=0.3)
        
        self.ov_net.set_title("Red (KB/s)", fontsize=10)
        self.ov_net.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        self.overview_canvas = FigureCanvasTkAgg(self.overview_fig, self.overview_frame)
        self.overview_canvas.draw()
        self.overview_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def start_monitoring(self):
        """Inicia el monitoreo de métricas"""
        if not self.tcp_client.is_connected():
            tk.messagebox.showerror("Error", "No hay conexión con el servidor")
            return
        
        self.monitoring = True
        self.update_interval = int(self.interval_var.get()) * 1000
        
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status_label.config(text="Monitoreando", foreground="green")
        
        # Iniciar loop de actualización
        self.update_metrics()
    
    def stop_monitoring(self):
        """Detiene el monitoreo de métricas"""
        self.monitoring = False
        
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_label.config(text="Detenido", foreground="red")
    
    def clear_data(self):
        """Limpia todos los datos de las gráficas"""
        self.cpu_data.clear()
        self.memory_data.clear()
        self.disk_data.clear()
        self.network_data.clear()
        
        # Limpiar gráficas
        self.update_plots()
    
    def update_metrics(self):
        """Actualiza las métricas desde el servidor"""
        if not self.monitoring:
            return
        
        def request_metrics():
            # Solicitar métricas actuales
            self.tcp_client.send_command("METRICAS")
        
        # Ejecutar solicitud en hilo separado
        threading.Thread(target=request_metrics, daemon=True).start()
        
        # Programar próxima actualización
        self.parent_frame.after(self.update_interval, self.update_metrics)
    
    def process_metrics_data(self, data_str):
        """Procesa los datos de métricas recibidos del servidor"""
        try:
            metrics = json.loads(data_str)
            timestamp = datetime.now()
            
            # Extraer valores
            cpu_val = metrics.get('cpu_percent', 0)
            memory_val = metrics.get('memory', {}).get('percent', 0)
            disk_val = metrics.get('disk', {}).get('percent', 0)
            network = metrics.get('network', {})
            
            # Agregar datos a las colas
            self.cpu_data.append({
                'time': timestamp,
                'value': cpu_val
            })
            
            self.memory_data.append({
                'time': timestamp,
                'value': memory_val
            })
            
            self.disk_data.append({
                'time': timestamp,
                'value': disk_val
            })
            
            self.network_data.append({
                'time': timestamp,
                'sent': network.get('bytes_sent', 0),
                'recv': network.get('bytes_recv', 0)
            })
            
            # Guardar en historial persistente
            self.save_metrics_to_history(cpu_val, memory_val, disk_val, network)
            
            # Actualizar gráficas
            self.update_plots()
            
        except json.JSONDecodeError as e:
            print(f"Error decodificando métricas: {e}")
        except Exception as e:
            print(f"Error procesando métricas: {e}")
    
    def update_plots(self):
        """Actualiza todas las gráficas"""
        if not self.cpu_data:
            return
        
        # Extraer datos para ploteo
        times = [d['time'] for d in self.cpu_data]
        cpu_values = [d['value'] for d in self.cpu_data]
        memory_values = [d['value'] for d in self.memory_data]
        disk_values = [d['value'] for d in self.disk_data]
        
        # Gráfica de CPU
        self.cpu_ax.clear()
        self.cpu_ax.plot(times, cpu_values, 'b-', linewidth=2)
        self.cpu_ax.set_title("Uso de CPU (%)")
        self.cpu_ax.set_ylabel("Porcentaje")
        self.cpu_ax.set_ylim(0, 100)
        self.cpu_ax.grid(True, alpha=0.3)
        self.cpu_ax.tick_params(axis='x', rotation=45)
        
        # Gráfica de Memoria
        self.memory_ax.clear()
        self.memory_ax.plot(times, memory_values, 'g-', linewidth=2)
        self.memory_ax.set_title("Uso de Memoria (%)")
        self.memory_ax.set_ylabel("Porcentaje")
        self.memory_ax.set_ylim(0, 100)
        self.memory_ax.grid(True, alpha=0.3)
        self.memory_ax.tick_params(axis='x', rotation=45)
        
        # Gráfica de Disco
        self.disk_ax.clear()
        self.disk_ax.plot(times, disk_values, 'r-', linewidth=2)
        self.disk_ax.set_title("Uso de Disco (%)")
        self.disk_ax.set_ylabel("Porcentaje")
        self.disk_ax.set_ylim(0, 100)
        self.disk_ax.grid(True, alpha=0.3)
        self.disk_ax.tick_params(axis='x', rotation=45)
        
        # Gráfica de Red
        if self.network_data:
            net_times = [d['time'] for d in self.network_data]
            sent_values = [d['sent'] for d in self.network_data]
            recv_values = [d['recv'] for d in self.network_data]
            
            self.net_ax1.clear()
            self.net_ax1.plot(net_times, sent_values, 'orange', linewidth=2)
            self.net_ax1.set_title("Tráfico de Red - Enviado (bytes/s)")
            self.net_ax1.set_ylabel("Bytes/s")
            self.net_ax1.grid(True, alpha=0.3)
            self.net_ax1.tick_params(axis='x', rotation=45)
            
            self.net_ax2.clear()
            self.net_ax2.plot(net_times, recv_values, 'purple', linewidth=2)
            self.net_ax2.set_title("Tráfico de Red - Recibido (bytes/s)")
            self.net_ax2.set_ylabel("Bytes/s")
            self.net_ax2.grid(True, alpha=0.3)
            self.net_ax2.tick_params(axis='x', rotation=45)
        
        # Gráficas de resumen
        # Mostrar solo los últimos 30 puntos para mejor visualización
        recent_times = times[-30:]
        recent_cpu = cpu_values[-30:]
        recent_memory = memory_values[-30:]
        recent_disk = disk_values[-30:]
        
        self.ov_cpu.clear()
        self.ov_cpu.plot(recent_times, recent_cpu, 'b-', linewidth=1)
        self.ov_cpu.set_title("CPU", fontsize=10)
        self.ov_cpu.set_ylim(0, 100)
        self.ov_cpu.grid(True, alpha=0.3)
        self.ov_cpu.tick_params(axis='x', rotation=45, labelsize=8)
        
        self.ov_mem.clear()
        self.ov_mem.plot(recent_times, recent_memory, 'g-', linewidth=1)
        self.ov_mem.set_title("Memoria", fontsize=10)
        self.ov_mem.set_ylim(0, 100)
        self.ov_mem.grid(True, alpha=0.3)
        self.ov_mem.tick_params(axis='x', rotation=45, labelsize=8)
        
        self.ov_disk.clear()
        self.ov_disk.plot(recent_times, recent_disk, 'r-', linewidth=1)
        self.ov_disk.set_title("Disco", fontsize=10)
        self.ov_disk.set_ylim(0, 100)
        self.ov_disk.grid(True, alpha=0.3)
        self.ov_disk.tick_params(axis='x', rotation=45, labelsize=8)
        
        if self.network_data:
            recent_net_times = net_times[-30:]
            recent_sent = [s/1024 for s in sent_values[-30:]]  # Convertir a KB
            recent_recv = [r/1024 for r in recv_values[-30:]]  # Convertir a KB
            
            self.ov_net.clear()
            self.ov_net.plot(recent_net_times, recent_sent, 'orange', linewidth=1, label='Enviado')
            self.ov_net.plot(recent_net_times, recent_recv, 'purple', linewidth=1, label='Recibido')
            self.ov_net.set_title("Red (KB/s)", fontsize=10)
            self.ov_net.grid(True, alpha=0.3)
            self.ov_net.legend(fontsize=8)
            self.ov_net.tick_params(axis='x', rotation=45, labelsize=8)
        
        # Ajustar layout y redibujar
        self.cpu_fig.tight_layout()
        self.memory_fig.tight_layout()
        self.disk_fig.tight_layout()
        self.network_fig.tight_layout()
        self.overview_fig.tight_layout()
        
        self.cpu_canvas.draw()
        self.memory_canvas.draw()
        self.disk_canvas.draw()
        self.network_canvas.draw()
        self.overview_canvas.draw()
