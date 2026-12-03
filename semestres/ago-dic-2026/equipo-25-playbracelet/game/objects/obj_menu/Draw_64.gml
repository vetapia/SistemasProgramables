draw_sprite_ext(spr_selector,0,pos_x,pos_y,1,1,direction - 90,c_white,1);

draw_line_direction(pos_x,pos_y,m_width,30,96);
draw_line_direction(pos_x,pos_y,m_width,330,96);

draw_line_direction(pos_x,pos_y,m_height,60,96);
draw_line_direction(pos_x,pos_y,m_height,120,96);

draw_line_direction(pos_x,pos_y,m_width,150,96);
draw_line_direction(pos_x,pos_y,m_width,210,96);

draw_line_direction(pos_x,pos_y,m_height,60,96);
draw_line_direction(pos_x,pos_y,m_height,120,96);

draw_line_direction(pos_x,pos_y,m_height,240,96);
draw_line_direction(pos_x,pos_y,m_height,300,96);

for(var i = 0; i < array_length(options); i++){
	var _data = options[i];
	switch(_data.pos){
		case 0:
			draw_text(pos_x+m_width/2,pos_y,_data.label);
			break;
		case 1:
			draw_text(pos_x,pos_y-m_height/2,_data.label);
			break;
		case 2:
			draw_text(pos_x-m_width/2,pos_y,_data.label);
			break;
		case 3:
			draw_text(pos_x,pos_y+m_height/2,_data.label);
			break;
		default: break;
	}
}

draw_text(500,500,option);