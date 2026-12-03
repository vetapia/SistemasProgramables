/// @description Procesar respuesta del documento Records/Games

var _id = async_load[? "id"];
var _status = async_load[? "status"];
var _http_code = async_load[? "http_status"];

if (_status == 1) exit;

if (_status < 0 || _http_code != 200) {
    show_debug_message("Error Firestore (" + string(_http_code) + "): " + string(async_load[? "result"]));
    exit;
}

if (_id == req_leer || _id == req_guardar) {
    var _datos = json_parse(async_load[? "result"]);

    if (is_struct(_datos) && variable_struct_exists(_datos, "fields")) {
        var _f = _datos.fields;

        if (variable_struct_exists(_f, "Game 1")) {
            global.g1_record = real(_f[$ "Game 1"].integerValue);
        }
        if (variable_struct_exists(_f, "Game 2")) {
            global.g2_record = real(_f[$ "Game 2"].integerValue);
        }

        show_debug_message("Récords -> Game 1: " + string(global.g1_record) + " | Game 2: " + string(global.g2_record));
    }
}