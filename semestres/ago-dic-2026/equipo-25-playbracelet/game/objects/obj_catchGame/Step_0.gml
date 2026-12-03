var _centerX = room_width/2;

switch(state){
	case 0:
		if(spawn_timer <= 0){
			state = 1;	
		}else spawn_timer--;
		break;
	case 1:
		if(spawn_timer <= 0){
			var _x = irandom_range(_centerX-spawn_width/2,_centerX+spawn_width/2);
			var _app = instance_create_layer(_x,-32,"Instances",obj_apple);
			_app.fall_speed = apple_speed;
	
			spawn_timer = apple_frec;
		}else spawn_timer--;
		break;
}

apple_frec = apple_frec_ori - int64((global.g1_points/10)*5);
apple_frec = clamp(apple_frec,30,1000);