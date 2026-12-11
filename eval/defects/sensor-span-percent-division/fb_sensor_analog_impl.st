rInterpolated := F_LinInterp(rX := GVL_Io.rTankLevelRaw, rX0 := 0.0, rY0 := 0.0, rX1 := 32767.0, rY1 := 100.0);
rEngValue := F_Scale(rRaw := rInterpolated, rRawMin := 0.0, rRawMax := 100.0, rEngMin := 0.0, rEngMax := 100.0);
sUnits := F_EngUnits(nUnitCode := nUnitCode);
rPercentOfSpan := ((rEngValue - rSpanMin) / (rSpanMax - rSpanMin)) * 100.0;
