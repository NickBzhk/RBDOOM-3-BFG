#pragma once
#include "policy.h"

extern idCVar g_immersiveHUD;

namespace immersive
{
// Transient single-player UI state. Never serialize a pending reveal.
inline int peekStart = -1;

inline void peek( const idCmdArgs& )
{
	if( !common->IsMultiplayer() && g_immersiveHUD.GetBool() && gameLocal.GetLocalPlayer() )
	{
		peekStart = gameLocal.time;
	}
}

inline float hudAlpha()
{
	if( common->IsMultiplayer() || !g_immersiveHUD.GetBool() )
	{
		peekStart = -1;
		return 1.0f;
	}
	return peekStart < 0 ? 0.0f : opacity( gameLocal.time - peekStart );
}

inline idVec3 pose( idPlayer* owner, const idDeclEntityDef* def, const idMat3& axis, bool flashlight )
{
	if( !owner || !def || flashlight || common->IsMultiplayer() || owner->health <= 0 )
	{
		return vec3_zero;
	}
	const float weight = poseWeight( owner->DefaultFov(), owner->CalcFov( true ) );
	if( weight == 0.0f )
	{
		return vec3_zero;
	}
	static const struct { const char* name; idVec3 offset; } poses[] = {
		{ "weapon_pistol", idVec3( 0, 2, 1.2f ) },
		{ "weapon_shotgun", idVec3( 5, 2.6f, 1.4f ) },
		{ "weapon_machinegun", idVec3( 2.8f, 1.6f, 1 ) },
		{ "weapon_chaingun", idVec3( 4, 1.25f, 0.65f ) },
		{ "weapon_plasmagun", idVec3( 3.6f, 2.1f, 1.1f ) },
		{ "weapon_rocketlauncher", idVec3( 4.6f, 1.45f, 0.55f ) },
		{ "weapon_shotgun_double", idVec3( 6, 2.4f, 1.3f ) }
	};
	for( const auto& entry : poses )
	{
		if( idStr::Icmp( def->GetName(), entry.name ) == 0 )
		{
			return ( entry.offset * axis ) * weight;
		}
	}
	return vec3_zero;
}
}
