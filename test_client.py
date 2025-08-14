# test_client.py
# Author: Script de pruebas para el cliente TCP
# Description: Pruebas automatizadas para validar funcionalidad del cliente

import unittest
import time
import threading
from tcp_client import TCPClient
from history_manager import HistoryManager
import os
import tempfile

class TestTCPClient(unittest.TestCase):
    """Pruebas para el cliente TCP"""
    
    def setUp(self):
        """Configuración inicial para las pruebas"""
        self.client = TCPClient()
        self.responses = []
        self.errors = []
        
        # Configurar callbacks para capturar respuestas
        self.client.set_response_callback(self.capture_response)
        self.client.set_error_callback(self.capture_error)
    
    def capture_response(self, response):
        """Captura respuestas del servidor"""
        self.responses.append(response)
    
    def capture_error(self, error):
        """Captura errores del cliente"""
        self.errors.append(error)
    
    def test_connection_invalid_server(self):
        """Prueba conexión a servidor inválido"""
        success, message = self.client.connect()
        self.assertFalse(success)
        self.assertIn("conectar", message.lower())
    
    def test_command_without_connection(self):
        """Prueba envío de comando sin conexión"""
        result = self.client.send_command("LISTAR")
        self.assertFalse(result)
    
    def test_connection_status(self):
        """Prueba estado de conexión"""
        self.assertFalse(self.client.is_connected())
    
    def tearDown(self):
        """Limpieza después de las pruebas"""
        if self.client.is_connected():
            self.client.disconnect()

class TestHistoryManager(unittest.TestCase):
    """Pruebas para el gestor de historial"""
    
    def setUp(self):
        """Configuración inicial para las pruebas"""
        # Usar archivo temporal para las pruebas
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.history_manager = HistoryManager(self.temp_file.name)
    
    def test_add_query(self):
        """Prueba agregar consulta al historial"""
        query_id = self.history_manager.add_query("LISTAR", "DATOS|proceso1", "OK")
        self.assertIsInstance(query_id, int)
        self.assertGreater(query_id, 0)
    
    def test_get_queries(self):
        """Prueba obtener consultas del historial"""
        # Agregar algunas consultas
        self.history_manager.add_query("CREAR|test|alta", "OK|Proceso creado", "OK")
        self.history_manager.add_query("LISTAR", "DATOS|test: info", "OK")
        
        queries = self.history_manager.get_queries()
        self.assertGreaterEqual(len(queries), 2)
        
        # Verificar estructura de consulta
        query = queries[0]
        required_fields = ['id', 'timestamp', 'command', 'response', 'status']
        for field in required_fields:
            self.assertIn(field, query)
    
    def test_get_query_by_id(self):
        """Prueba obtener consulta específica por ID"""
        query_id = self.history_manager.add_query("TEST", "OK|Test", "OK")
        
        query = self.history_manager.get_query_by_id(query_id)
        self.assertIsNotNone(query)
        self.assertEqual(query['command'], "TEST")
        
        # Probar ID inexistente
        nonexistent = self.history_manager.get_query_by_id(99999)
        self.assertIsNone(nonexistent)
    
    def test_delete_query(self):
        """Prueba eliminar consulta del historial"""
        query_id = self.history_manager.add_query("DELETE_TEST", "OK|Test", "OK")
        
        # Verificar que existe
        query = self.history_manager.get_query_by_id(query_id)
        self.assertIsNotNone(query)
        
        # Eliminar y verificar
        success = self.history_manager.delete_query(query_id)
        self.assertTrue(success)
        
        query = self.history_manager.get_query_by_id(query_id)
        self.assertIsNone(query)
        
        # Probar eliminar ID inexistente
        success = self.history_manager.delete_query(99999)
        self.assertFalse(success)
    
    def test_clear_queries(self):
        """Prueba limpiar todo el historial"""
        # Agregar consultas
        self.history_manager.add_query("TEST1", "OK|1", "OK")
        self.history_manager.add_query("TEST2", "OK|2", "OK")
        
        queries_before = self.history_manager.get_queries()
        self.assertGreater(len(queries_before), 0)
        
        # Limpiar historial
        self.history_manager.clear_queries()
        
        queries_after = self.history_manager.get_queries()
        self.assertEqual(len(queries_after), 0)
    
    def test_update_process_cache(self):
        """Prueba actualización del cache de procesos"""
        process_data = "1: {'nombre': 'test', 'prioridad': 'alta', 'estado': 'activo'}"
        self.history_manager.update_process_cache(process_data)
        
        cached = self.history_manager.get_cached_processes()
        self.assertIn('1', cached)
        self.assertEqual(cached['1']['nombre'], 'test')
    
    def test_session_management(self):
        """Prueba gestión de sesiones"""
        session_id = self.history_manager.start_session("localhost:12345")
        self.assertIsInstance(session_id, int)
        
        sessions = self.history_manager.get_sessions()
        self.assertGreater(len(sessions), 0)
        
        # Finalizar sesión
        self.history_manager.end_session(session_id)
        
        sessions = self.history_manager.get_sessions()
        last_session = sessions[-1]
        self.assertIsNotNone(last_session.get('end_time'))
    
    def test_statistics(self):
        """Prueba generación de estadísticas"""
        # Agregar datos de prueba
        self.history_manager.add_query("TEST1", "OK|1", "OK")
        self.history_manager.add_query("TEST2", "ERROR|2", "ERROR")
        self.history_manager.start_session("test:123")
        
        stats = self.history_manager.get_statistics()
        
        required_stats = [
            'total_queries', 'successful_queries', 'failed_queries',
            'cached_processes', 'total_sessions'
        ]
        
        for stat in required_stats:
            self.assertIn(stat, stats)
        
        self.assertGreaterEqual(stats['total_queries'], 2)
        self.assertGreaterEqual(stats['successful_queries'], 1)
        self.assertGreaterEqual(stats['failed_queries'], 1)
    
    def tearDown(self):
        """Limpieza después de las pruebas"""
        try:
            os.unlink(self.temp_file.name)
        except:
            pass

class TestIntegration(unittest.TestCase):
    """Pruebas de integración"""
    
    def test_client_history_integration(self):
        """Prueba integración entre cliente e historial"""
        # Usar archivo temporal
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        temp_file.close()
        
        try:
            history = HistoryManager(temp_file.name)
            client = TCPClient()
            
            # Simular sesión
            session_id = history.start_session("test:12345")
            self.assertIsNotNone(session_id)
            
            # Simular consultas
            history.add_query("LISTAR", "DATOS|test", "OK")
            history.add_query("CREAR|proc|alta", "OK|Creado", "OK")
            
            # Verificar estadísticas
            stats = history.get_statistics()
            self.assertEqual(stats['total_queries'], 2)
            self.assertEqual(stats['successful_queries'], 2)
            
            # Finalizar sesión
            history.end_session(session_id)
            
        finally:
            try:
                os.unlink(temp_file.name)
            except:
                pass

def run_connection_test():
    """Ejecuta prueba de conexión real (requiere servidor activo)"""
    print("\n" + "="*50)
    print("PRUEBA DE CONEXIÓN REAL")
    print("="*50)
    print("NOTA: Esta prueba requiere que el servidor esté ejecutándose")
    print("Para ejecutarla, inicie el servidor primero con:")
    print("  cd ../tcprocesses")
    print("  python main.py")
    print()
    
    response = input("¿El servidor está ejecutándose? (s/n): ").lower().strip()
    
    if response == 's' or response == 'si':
        print("\nProbando conexión al servidor...")
        
        client = TCPClient()
        responses = []
        errors = []
        
        def capture_response(resp):
            responses.append(resp)
            print(f"[RESPUESTA] {resp}")
        
        def capture_error(err):
            errors.append(err)
            print(f"[ERROR] {err}")
        
        client.set_response_callback(capture_response)
        client.set_error_callback(capture_error)
        
        # Intentar conexión
        success, message = client.connect()
        print(f"Conexión: {'✓' if success else '✗'} {message}")
        
        if success:
            print("\nEnviando comandos de prueba...")
            
            # Probar comandos
            test_commands = [
                "AYUDA",
                "LISTAR", 
                "CREAR|TestProcess|media",
                "LISTAR",
                "ELIMINAR|1",
                "LISTAR"
            ]
            
            for cmd in test_commands:
                print(f"\nEnviando: {cmd}")
                client.send_command(cmd)
                time.sleep(1)  # Esperar respuesta
            
            print("\nDesconectando...")
            client.disconnect()
            
            print(f"\n✓ Prueba completada. Respuestas recibidas: {len(responses)}")
        
        else:
            print("✗ No se pudo conectar al servidor")
    
    else:
        print("Prueba de conexión omitida")

def main():
    """Función principal para ejecutar las pruebas"""
    print("EJECUTANDO PRUEBAS DEL CLIENTE TCP")
    print("="*60)
    
    # Ejecutar pruebas unitarias
    print("\n1. PRUEBAS UNITARIAS")
    print("-"*30)
    
    # Crear suite de pruebas
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Agregar pruebas
    suite.addTests(loader.loadTestsFromTestCase(TestTCPClient))
    suite.addTests(loader.loadTestsFromTestCase(TestHistoryManager))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Ejecutar pruebas
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Mostrar resumen
    print(f"\n{'='*60}")
    print("RESUMEN DE PRUEBAS UNITARIAS")
    print(f"{'='*60}")
    print(f"Pruebas ejecutadas: {result.testsRun}")
    print(f"Exitosas: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Fallidas: {len(result.failures)}")
    print(f"Errores: {len(result.errors)}")
    
    if result.failures:
        print("\nFALLOS:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback.split('AssertionError: ')[-1].split(chr(10))[0]}")
    
    if result.errors:
        print("\nERRORES:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback.split(chr(10))[-2]}")
    
    # Prueba de conexión real (opcional)
    print(f"\n{'='*60}")
    print("2. PRUEBA DE CONEXIÓN REAL (OPCIONAL)")
    print("-"*40)
    run_connection_test()
    
    print(f"\n{'='*60}")
    print("PRUEBAS COMPLETADAS")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
