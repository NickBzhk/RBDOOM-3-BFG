	// Keep the transition in game time and follow the weapon script's actual reload state.
	renderEntity.weaponDefocus = 0.0f;
	const float defocusStrength = g_weaponFocus.GetBool() ? 0.8f : 0.0f;
	if( showViewModel && !isPlayerFlashlight && !common->IsMultiplayer() && defocusStrength > 0.0f )
	{
		const bool reloading = IsReloading();
		if( viewModelFocusTime < 0 || viewModelFocusTime > gameLocal.time )
		{
			viewModelDefocus = reloading ? 0.0f : 1.0f;
		}
		const float elapsed = static_cast<float>( gameLocal.time - viewModelFocusTime );
		const float change = reloading ? -elapsed / 120.0f : elapsed / 220.0f;
		viewModelDefocus = idMath::ClampFloat( 0.0f, 1.0f, viewModelDefocus + change );
		viewModelFocusTime = gameLocal.time;

		const float focusBlend = viewModelDefocus * viewModelDefocus * ( 3.0f - 2.0f * viewModelDefocus );
		// Protect the gun on the first reload frame, while the scene still fades into blur.
		// The minimum negative value also keeps the protection mask active at fade endpoints.
		renderEntity.weaponDefocus = reloading ?
			-Max( 1.0f / 255.0f, defocusStrength * ( 1.0f - focusBlend ) ) :
			defocusStrength * ( 2.0f * focusBlend - 1.0f );
	}
	else
	{
		viewModelFocusTime = -1;
	}
