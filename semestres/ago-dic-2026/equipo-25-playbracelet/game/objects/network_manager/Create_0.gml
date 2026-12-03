/// @description Iniciar Servidor UDP

puerto_udp = 6510;
servidor = network_create_server(network_socket_udp, puerto_udp, 20);

if (servidor < 0) {
    show_debug_message("ERROR: No se pudo abrir el puerto " + string(puerto_udp));
} else {
    show_debug_message("ÉXITO: Servidor UDP escuchando en el puerto " + string(puerto_udp));
}

// Variables globales de telemetría
global.giroX = 0;
global.flex1 = 4;
global.badPlace = 0;
global.distancia = 100;

// Monitoreo de conexión activa
global.esp32_conectado = false;
global.ultimo_paquete_ms = current_time;