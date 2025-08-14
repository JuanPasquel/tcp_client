# tcp_client.py
# Author: Cliente TCP para conexión con servidor de procesos
# Description: Módulo para manejar la comunicación TCP con el servidor

import socket
import threading
import time
from typing import Optional, Tuple

class TCPClient:
    """Cliente TCP para comunicarse con el servidor de procesos"""
    
    def __init__(self, host: str = "localhost", port: int = 12345):
        self.host = host
        self.port = port
        self.socket: Optional[socket.socket] = None
        self.connected = False
        self.response_callback = None
        self.error_callback = None
        
    def connect(self) -> Tuple[bool, str]:
        """
        Establece conexión con el servidor
        Returns: (success, message)
        """
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10)  # Timeout de 10 segundos
            self.socket.connect((self.host, self.port))
            
            # Recibir mensaje de bienvenida
            welcome_msg = self.socket.recv(1024).decode()
            self.connected = True
            
            # Iniciar hilo para escuchar respuestas
            self.listen_thread = threading.Thread(target=self._listen_responses, daemon=True)
            self.listen_thread.start()
            
            return True, f"Conectado al servidor: {welcome_msg.strip()}"
            
        except socket.timeout:
            return False, "Timeout: No se pudo conectar al servidor"
        except ConnectionRefusedError:
            return False, "Conexión rechazada: Servidor no disponible"
        except Exception as e:
            return False, f"Error de conexión: {str(e)}"
    
    def disconnect(self):
        """Desconecta del servidor"""
        self.connected = False
        if self.socket:
            try:
                self.send_command("SALIR")
                time.sleep(0.1)  # Dar tiempo para que el servidor procese
                self.socket.close()
            except:
                pass
            self.socket = None
    
    def send_command(self, command: str) -> bool:
        """
        Envía un comando al servidor
        Args:
            command: Comando a enviar
        Returns: True si se envió correctamente, False en caso contrario
        """
        if not self.connected or not self.socket:
            return False
            
        try:
            self.socket.sendall(command.encode())
            return True
        except Exception as e:
            if self.error_callback:
                self.error_callback(f"Error enviando comando: {str(e)}")
            return False
    
    def _listen_responses(self):
        """Hilo para escuchar respuestas del servidor"""
        while self.connected and self.socket:
            try:
                response = self.socket.recv(4096).decode(errors='ignore')
                if response:
                    if self.response_callback:
                        self.response_callback(response.strip())
                else:
                    # El servidor cerró la conexión
                    self.connected = False
                    if self.error_callback:
                        self.error_callback("Servidor desconectado")
                    break
                    
            except socket.timeout:
                continue
            except Exception as e:
                if self.connected:  # Solo reportar error si esperábamos estar conectados
                    if self.error_callback:
                        self.error_callback(f"Error recibiendo datos: {str(e)}")
                break
    
    def set_response_callback(self, callback):
        """Establece el callback para manejar respuestas del servidor"""
        self.response_callback = callback
    
    def set_error_callback(self, callback):
        """Establece el callback para manejar errores"""
        self.error_callback = callback
    
    def is_connected(self) -> bool:
        """Verifica si está conectado al servidor"""
        return self.connected
