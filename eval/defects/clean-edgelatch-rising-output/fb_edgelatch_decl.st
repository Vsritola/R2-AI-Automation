FUNCTION_BLOCK FB_EdgeLatch
VAR_INPUT
	bIn : BOOL;
	bReset : BOOL;
END_VAR
VAR_OUTPUT
	bLatched : BOOL;
	bRising : BOOL;
END_VAR
VAR
	rtrigIn : R_TRIG;
	ftrigReset : F_TRIG;
END_VAR
