CASE nUnitCode OF
	0: F_EngUnits := 'degC';
	1: F_EngUnits := 'bar';
	2: F_EngUnits := 'L/min';
	3: F_EngUnits := 'mm';
	4: F_EngUnits := 'kPa';
ELSE
	F_EngUnits := '';
END_CASE
