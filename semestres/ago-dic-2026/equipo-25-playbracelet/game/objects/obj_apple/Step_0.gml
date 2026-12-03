y += fall_speed;
image_angle += 2;

if(y > room_height + 32){
	if(instance_exists(obj_catchGame)) obj_catchGame.lifes--;
	instance_destroy();
}