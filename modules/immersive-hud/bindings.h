#pragma once

namespace immersive
{
// Pre-feature profiles restore every key after default.cfg, including empty slots.
// Only upgrade the original duplicate jump layout. Never reclaim a custom slot.
inline void upgradeBindings( const idDict& archived )
{
	if( archived.FindKey( "g_immersiveHUD" ) ||
			!idKeyInput::KeyIsBoundTo( K_SPACE, "_moveup" ) ||
			!idKeyInput::KeyIsBoundTo( K_MOUSE2, "_moveup" ) ||
			*idKeyInput::GetBinding( K_H ) || *idKeyInput::GetBinding( K_MOUSE3 ) ||
			idKeyInput::NumBinds( "_zoom" ) || idKeyInput::NumBinds( "hudPeek" ) )
	{
		return;
	}

	idKeyInput::SetBinding( K_MOUSE2, "_zoom" );
	idKeyInput::SetBinding( K_H, "hudPeek" );
	idKeyInput::SetBinding( K_MOUSE3, "hudPeek" );
}
}
