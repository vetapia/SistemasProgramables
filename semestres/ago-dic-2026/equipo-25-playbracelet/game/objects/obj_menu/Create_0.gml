options = [
	{label:"Recolector de manzanas",pos:0,onClick: function(){room_goto(rm_game1)}},
	{label:"City Defender",pos:2,onClick: function(){room_goto(rm_game2)}}
];


mouse_angle = 0;
direction = 0;

option = -1;

m_width = 24*15;
m_height = 24*12;

var _cenX = display_get_gui_width()/2;
var _cenY = display_get_gui_height()/2;

pos_x = _cenX;
pos_y = _cenY;