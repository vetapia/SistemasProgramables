/// @description REST API para Firestore (Records/Games)

project_id = "sistemas-programables-a572a"; // Reemplaza con el ID de tu proyecto en Firebase
firestore_url = "https://firestore.googleapis.com/v1/projects/" + project_id + "/databases/(default)/documents/Records/Games";

req_guardar = -1;
req_leer = -1;

// 1. Descargar (GET) los valores de Game 1 y Game 2
obtener_records = function() {
    req_leer = http_get(firestore_url);
};

// 2. Actualizar (PATCH) solo el campo del juego correspondiente (1 o 2)
guardar_record = function(_numero_juego, _puntaje) {
    var _puntaje_int = round(_puntaje);

    // Evita sobrescribir un récord mayor con una puntuación menor
    if (_numero_juego == 1 && _puntaje_int <= global.g1_record) exit;
    if (_numero_juego == 2 && _puntaje_int <= global.g2_record) exit;

    var _nombre_campo = "Game " + string(_numero_juego);
    var _mask_url = "%60Game%20" + string(_numero_juego) + "%60";

    var _campos = {};
    _campos[$ _nombre_campo] = { integerValue: string(_puntaje_int) };

    var _json = json_stringify({ fields: _campos });
    var _headers = ds_map_create();
    ds_map_add(_headers, "Content-Type", "application/json");

    var _url_patch = firestore_url + "?updateMask.fieldPaths=" + _mask_url;
    req_guardar = http_request(_url_patch, "PATCH", _headers, _json);
    ds_map_destroy(_headers);
};

// Cargar los récords actuales al iniciar el juego
obtener_records();