FUNCTION_BLOCK FB_Pid
VAR_INPUT
	rSetpoint : REAL;
	rFeedback : REAL;
	stParams : ST_PidParams;
END_VAR
VAR_OUTPUT
	rOutput : REAL;
	rIntegralTerm : REAL;
END_VAR
VAR
	rError : REAL;
	rIntegral : REAL;
	rGainInternal : REAL;
END_VAR
