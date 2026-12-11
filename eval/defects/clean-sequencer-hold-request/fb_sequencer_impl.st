CASE eState OF
	Idle:
		IF bStationRunRequest AND GVL_Plant.bLineRunning THEN
			eState := Starting;
		END_IF
	Starting:
		eState := Running;
	Running:
		IF bHoldRequest THEN
			eState := Holding;
		ELSIF NOT bStationRunRequest THEN
			eState := Stopping;
		END_IF
	Stopping:
		eState := Idle;
	Holding:
		IF NOT bHoldRequest THEN
			eState := Running;
		END_IF
	Faulted:
		;
END_CASE
