/// @description Recibir telemetría UDP desde MicroPython

var _tipo = async_load[? "type"];

if (_tipo == network_type_data) {
    var _buf = async_load[? "buffer"];
    buffer_seek(_buf, buffer_seek_start, 0);
    var _raw_json = buffer_read(_buf, buffer_text);

    try {
        var _datos = json_parse(_raw_json);

        if (variable_struct_exists(_datos, "inclinacion")) {
            global.giroX = _datos.inclinacion;
        }
        if (variable_struct_exists(_datos, "flex1")) {
            global.flex1 = _datos.flex1;
        }
        if (variable_struct_exists(_datos, "lugar_apretado")) {
            global.badPlace = _datos.lugar_apretado;
        } else if (variable_struct_exists(_datos, "ir")) {
            global.badPlace = (_datos.ir == 0) ? 1 : 0;
        }
        if (variable_struct_exists(_datos, "distancia")) {
            global.distancia = _datos.distancia;
        }

        global.esp32_conectado = true;
        global.ultimo_paquete_ms = current_time;
    } catch (_error) {
        show_debug_message("Trama JSON ignorada: " + _raw_json);
    }
}