///@param {Id.Instance} ins
function instance_get_center(ins){
	if(instance_exists(ins)){
		with(ins){
			var _cenX = bbox_right - ((bbox_right - bbox_left)/2);
			var _cenY = bbox_bottom - ((bbox_bottom - bbox_top)/2);
			
			var _struct = {
				cx: _cenX,
				cy: _cenY
			}
			return _struct;
		}
	}else return -1;
}


function get_records(){
	if(instance_exists(obj_firestore)){
		var _f = obj_firestore;
		_f.obtener_records();
	}
}


function draw_line_direction(_x, _y, _largo, _direccion, _offset = 0, _grosor = 1, _color = draw_get_color()) {
    var _x1 = _x + lengthdir_x(_offset, _direccion);
    var _y1 = _y + lengthdir_y(_offset, _direccion);
    var _x2 = _x1 + lengthdir_x(_largo, _direccion);
    var _y2 = _y1 + lengthdir_y(_largo, _direccion);

    if (_grosor <= 1) {
        draw_line_color(_x1, _y1, _x2, _y2, _color, _color);
    } else {
        draw_line_width_color(_x1, _y1, _x2, _y2, _grosor, _color, _color);
    }
}