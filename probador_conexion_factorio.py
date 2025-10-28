from pyModbusTCP.client import ModbusClient
import time

# --- Configuración (Consistente con python_bridge.py) ---
FACTORY_IO_HOST = 'localhost' # O la IP donde corre Factory I/O
FACTORY_IO_PORT = 502

# --- Direcciones Modbus ---
MOTOR_COIL = 0       # Coil 0 para la cinta transportadora
SENSOR_INPUT = 0     # Discrete Input 0 para el sensor de final de línea

# Crear una instancia del cliente Modbus TCP, igual que en el script principal
client = ModbusClient(host=FACTORY_IO_HOST, port=FACTORY_IO_PORT, auto_open=True, debug=False)

# Conectar al PLC
print(f"Conectando a Factory I/O en {FACTORY_IO_HOST}:{FACTORY_IO_PORT}...")
if not client.is_open:
    print("Error: No se pudo conectar. Asegúrate de que Factory I/O esté corriendo y el driver Modbus activo.")
    exit()

print("Conexión exitosa. Iniciando panel de control de prueba.")

# Bucle infinito
while True:
    try:
        # Leer el estado del sensor en el input 0
        sensor_values = client.read_discrete_inputs(SENSOR_INPUT, 1)

        # Asignar a la variable el estado del sensor
        # Si la lectura falla, asumimos que el sensor está activado para seguridad
        sensor_state = sensor_values[0] if sensor_values else True
        print(f"\nEstado actual del sensor: {'ACTIVADO (Caja presente)' if sensor_state else 'LIBRE'}")

        # Mostrar menú de ENCENDIDO Y PARADA de la cinta
        print("----- TABLERO DE CONTROL VIRTUAL -----")
        print("1. ENCENDER cinta")
        print("0. APAGAR cinta")
        print("--------------------------------------")

        opcion = input("Ingrese su opción: ")

        if opcion == "1":
            if not sensor_state: # Solo arranca si el sensor está libre
                client.write_single_coil(MOTOR_COIL, True)
                print(">> ¡Cinta en funcionamiento!")
            else:
                print(">> ¡Cinta no puede arrancar, hay una caja al final de línea!")
        elif opcion == "0":
            client.write_single_coil(MOTOR_COIL, False)
            print(">> ¡Cinta parada por el usuario!")
        else:
            print("Opción incorrecta. Vuelva a intentarlo.")

    except KeyboardInterrupt:
        print("\nDeteniendo el script de prueba.")
        break

# Desconectar del PLC
client.close()
print("Conexión con Factory I/O cerrada.")