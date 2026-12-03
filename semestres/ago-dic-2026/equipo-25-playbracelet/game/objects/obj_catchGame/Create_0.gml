/*
-----------------------Game States----------------------------
| 0 - Menu
| 1 - Game Start
| 2 - Game Over
--------------------------------------------------------------
*/

state = 0;

lifes = 3;

apple_frec_ori = 5*60;
apple_frec = apple_frec_ori;
apple_speed = 2;
spawn_width = 32*8;

spawn_timer = 6*60;

get_records();

global.g1_points = 0;