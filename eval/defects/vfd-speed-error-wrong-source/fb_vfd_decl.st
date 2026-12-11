FUNCTION_BLOCK FB_Vfd
VAR_INPUT
	rFreqSetpoint : REAL;
	bEnable : BOOL;
END_VAR
VAR_OUTPUT
	stStatus : ST_MotorStatus;
	rSpeedError : REAL;
END_VAR
VAR
	fbMotor : FB_Motor;
	fbRamp : FB_Ramp;
	stCmd : ST_MotorCmd;
	rRampedFreq : REAL;
END_VAR
