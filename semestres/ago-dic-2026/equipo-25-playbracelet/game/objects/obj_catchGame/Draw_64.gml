var _centerX = display_get_gui_width()/2;
var _w = display_get_gui_width();
var _centerY = display_get_gui_height()/2;

draw_set_halign(fa_middle);
draw_set_font(fnt_gui);

if(state == 1){
	draw_text(_centerX,24,$"Puntuación máxima: {global.g1_record}");
	draw_text(_centerX,64,$"Puntuación: {global.g1_points}");

	draw_set_halign(fa_right);
	draw_text(_w-48,24,"Vidas");
	for(var i=0; i < 3; i++){
		if(i+1 <= lifes) draw_sprite_ext(spr_apple,0,_w+(-32-(24*i))*2,32*2,2,2,0,c_white,1);	
		else draw_sprite_ext(spr_miss,0,_w+(-32-(24*i))*2,32*2,2,2,0,c_white,1);
	}
}else if(state == 0){
	draw_set_color(c_yellow);
	draw_text_transformed(_centerX,_centerY,"Prepárate",3,3,0);
	draw_set_color(c_white);
	draw_text(_centerX,_centerY+48,$"El juego empezará en: {int64(spawn_timer/60)+1}")
}