FUNCTION_BLOCK FB_Sensor_Analog
VAR_INPUT
	nUnitCode : INT;
	rSpanMin : REAL;
	rSpanMax : REAL;
END_VAR
VAR_OUTPUT
	rEngValue : REAL;
	sUnits : STRING(16);
	rPercentOfSpan : REAL;
END_VAR
VAR
	rInterpolated : REAL;
END_VAR
