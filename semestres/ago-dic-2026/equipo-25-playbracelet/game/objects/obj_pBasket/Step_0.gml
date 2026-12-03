var _in = global.inputs;

x += (_in.right - _in.left)*walksp;

x += _in.angle*walksp;

x = clamp(x,32,room_width-32);