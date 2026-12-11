fbSensor(bRawInput := bRun);
fbInterlock();
tonTripDelay(IN := fbInterlock.bTripped, PT := T#2S);
fbVfd(rFreqSetpoint := rSpeed, bEnable := bRun AND NOT tonTripDelay.Q);
bJammed := fbVfd.stStatus.bFault AND fbSensor.bDetected;
