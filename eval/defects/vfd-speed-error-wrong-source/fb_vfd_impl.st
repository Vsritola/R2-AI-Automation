fbRamp(rTarget := rFreqSetpoint, rRate := 10.0);
rRampedFreq := F_Scale(rRaw := fbRamp.rOutput, rRawMin := 0.0, rRawMax := 100.0, rEngMin := 0.0, rEngMax := 100.0);
stCmd.bRun := bEnable;
stCmd.rSpeedSetpoint := rRampedFreq;
fbMotor(stCmd := stCmd);
stStatus := fbMotor.stStatus;
rSpeedError := rFreqSetpoint - rRampedFreq;
