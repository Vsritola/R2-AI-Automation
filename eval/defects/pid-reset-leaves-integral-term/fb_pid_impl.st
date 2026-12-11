rError := rSetpoint - rFeedback;
rIntegral := rIntegral + (rError * stParams.rTn);
rIntegralTerm := rIntegral;
rOutput := F_Clamp(rValue := (rError * rGainInternal) + rIntegral, rMin := stParams.rOutMin, rMax := stParams.rOutMax);
