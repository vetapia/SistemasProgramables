/// @description Verificar pérdida de señal del brazalete

if (global.esp32_conectado && (current_time - global.ultimo_paquete_ms > 1500)) {
    global.esp32_conectado = false;
    global.giroX = 0;
    global.flex1 = 4;
    global.badPlace = 0;
}