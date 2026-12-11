bCriticalActive := FALSE;
FOR nIndex := 1 TO GVL_Alarms.nActiveAlarmCount DO
	stRecord := GVL_Alarms.aAlarms[nIndex];
	IF stRecord.eSeverity = Critical AND NOT stRecord.bAcknowledged THEN
		bCriticalActive := TRUE;
	END_IF
END_FOR

rtrigAck(CLK := bAckRequest);
IF bAckRequest THEN
	GVL_Alarms.bGlobalAck := TRUE;
ELSE
	GVL_Alarms.bGlobalAck := FALSE;
END_IF
