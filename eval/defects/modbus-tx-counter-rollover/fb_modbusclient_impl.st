fbEdgeLatch(bIn := bEnable, bReset := NOT bEnable);
IF fbEdgeLatch.bLatched THEN
	wCrc := F_Crc16(aData := aTxBuffer, nLen := 8);
	uiTxCount := uiTxCount + 1;
	bConnected := GVL_Plant.bLineRunning;
ELSE
	bConnected := FALSE;
END_IF
