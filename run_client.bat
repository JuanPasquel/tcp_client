@echo off
REM run_client.bat
REM Script para ejecutar el cliente de monitoreo de procesos

echo ============================================
echo  CLIENTE TCP PARA MONITOREO DE PROCESOS
echo ============================================
echo.

:menu
echo Seleccione una opcion:
echo.
echo 1. Ejecutar cliente con interfaz grafica (GUI)
echo 2. Ejecutar cliente de consola
echo 3. Ejecutar pruebas del cliente
echo 4. Ver archivos del proyecto
echo 5. Limpiar historial local
echo 6. Salir
echo.
set /p choice="Ingrese su opcion (1-6): "

if "%choice%"=="1" goto gui
if "%choice%"=="2" goto console
if "%choice%"=="3" goto tests
if "%choice%"=="4" goto files
if "%choice%"=="5" goto clean
if "%choice%"=="6" goto exit
goto invalid

:gui
echo.
echo Iniciando cliente con interfaz grafica...
echo Asegurese de que el servidor este ejecutandose en ../tcprocesses
echo.
python main.py
pause
goto menu

:console
echo.
echo Iniciando cliente de consola...
echo Asegurese de que el servidor este ejecutandose en ../tcprocesses
echo.
python console_client.py
pause
goto menu

:tests
echo.
echo Ejecutando pruebas del cliente...
echo.
python test_client.py
pause
goto menu

:files
echo.
echo Archivos del proyecto:
echo.
dir /b *.py
echo.
if exist process_history.json (
    echo Archivo de historial encontrado: process_history.json
    echo Tamaño: 
    dir process_history.json | find "process_history.json"
) else (
    echo No se encontro archivo de historial (se creara al usar la aplicacion)
)
echo.
pause
goto menu

:clean
echo.
echo Limpiando historial local...
if exist process_history.json (
    del process_history.json
    echo Historial eliminado exitosamente.
) else (
    echo No se encontro archivo de historial para eliminar.
)
echo.
pause
goto menu

:invalid
echo.
echo Opcion invalida. Por favor seleccione una opcion valida.
echo.
pause
goto menu

:exit
echo.
echo Gracias por usar el Cliente TCP para Monitoreo de Procesos!
echo.
pause
