FUNCTION_BLOCK FB_AlarmManager
VAR_INPUT
	eSeverityFilter : E_AlarmSeverity;
	bAckRequest : BOOL;
END_VAR
VAR_OUTPUT
	bCriticalActive : BOOL;
END_VAR
VAR
	nIndex : INT;
	stRecord : ST_AlarmRecord;
	rtrigAck : R_TRIG;
END_VAR
