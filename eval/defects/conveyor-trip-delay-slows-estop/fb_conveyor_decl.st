FUNCTION_BLOCK FB_Conveyor
VAR_INPUT
	bRun : BOOL;
	rSpeed : REAL;
END_VAR
VAR_OUTPUT
	bJammed : BOOL;
END_VAR
VAR
	fbVfd : FB_Vfd;
	fbSensor : FB_Sensor_Discrete;
	fbInterlock : FB_Interlock;
	tonTripDelay : TON;
END_VAR
