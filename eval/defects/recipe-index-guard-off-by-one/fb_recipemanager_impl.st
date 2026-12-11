bIndexRejected := FALSE;
IF bLoad THEN
	IF nRequestedIndex >= 0 AND nRequestedIndex <= 16 THEN
		GVL_Recipe.nSelectedRecipeIndex := nRequestedIndex;
		GVL_Recipe.stActiveRecipe := GVL_Recipe.aRecipeStore[nRequestedIndex];
	ELSE
		bIndexRejected := TRUE;
	END_IF
END_IF
stActive := GVL_Recipe.stActiveRecipe;
