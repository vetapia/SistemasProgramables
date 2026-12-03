var _in = global.inputs;

direction -= _in.angle;

if(direction >= 90-30 && direction <= 90+30) option = 1;
else if(direction >= 180-30 && direction <= 180+30) option = 2;
else if(direction >= 270-30 && direction <= 270+30) option = 3;
else if(direction >= 360 - 30 || direction <= 30) option = 0;
else option = -1;

if(global.flex1 > 10){
	for(var i = 0; i < array_length(options); i++){
		var _data = options[i];
		if(_data.pos == option){
			_data.onClick();
			break;
		}
	}
}