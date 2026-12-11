rtrigIn(CLK := bIn);
ftrigReset(CLK := bReset);
bRising := rtrigIn.Q;
IF rtrigIn.Q THEN
	bLatched := TRUE;
END_IF
IF bReset THEN
	bLatched := FALSE;
END_IF
