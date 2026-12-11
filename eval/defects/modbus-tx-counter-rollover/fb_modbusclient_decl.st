FUNCTION_BLOCK FB_ModbusClient
VAR_INPUT
	bEnable : BOOL;
END_VAR
VAR_OUTPUT
	bConnected : BOOL;
	uiTxCount : UINT;
END_VAR
VAR
	sServerAddress : STRING(15) := '192.0.2.10';
	nServerPort : UINT := 502;
	fbEdgeLatch : FB_EdgeLatch;
	aTxBuffer : ARRAY[0..255] OF BYTE;
	wCrc : WORD;
END_VAR
