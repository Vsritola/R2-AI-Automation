IF rMin > rMax THEN
	F_Clamp := rMin;
ELSIF rValue < rMin THEN
	F_Clamp := rMin;
ELSIF rValue > rMax THEN
	F_Clamp := rMax;
ELSE
	F_Clamp := rValue;
END_IF
