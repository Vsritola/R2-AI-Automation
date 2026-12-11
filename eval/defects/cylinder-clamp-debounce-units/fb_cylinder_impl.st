GVL_Io.xCapperClamp := bExtend;
fbDebounce(bIn := GVL_Io.xCapperSensor, tDebounce := T#250S);
fbEdgeLatch(bIn := fbDebounce.bOut, bReset := NOT bExtend);
bAtExtendedLimit := fbEdgeLatch.bLatched;
