#pragma once
#include "game.h"

extern idCVar g_weaponLowerTime;

namespace forkMotion
{
inline const idDeclEntityDef* activeWeapon = nullptr;

inline float reach( const char* name )
{
	if( !idStr::Icmp( name, "weapon_pistol" ) ) return 28;
	if( !idStr::Icmp( name, "weapon_machinegun" ) || !idStr::Icmp( name, "weapon_plasmagun" ) ) return 40;
	if( !idStr::Icmp( name, "weapon_shotgun" ) || !idStr::Icmp( name, "weapon_shotgun_double" ) ||
		!idStr::Icmp( name, "weapon_chaingun" ) || !idStr::Icmp( name, "weapon_rocketlauncher" ) ) return 48;
	return 0;
}

inline void updateWeapon( idPlayer* player, const idDeclEntityDef* def, bool ready,
						  const idVec3& eye, const idMat3& axis )
{
	if( common->IsMultiplayer() ) return;
	const float length = def ? reach( def->GetName() ) : 0;
	if( activeWeapon != def || !length || player->health <= 0 || gameLocal.inCinematic )
	{
		activeWeapon = nullptr;
		state.idleSince = state.lastPose = -1;
		state.low = state.wall = 0;
		if( !length || player->health <= 0 || gameLocal.inCinematic ) return;
		activeWeapon = def;
	}

	const bool busy = !ready || ( player->usercmd.buttons & ( BUTTON_ATTACK | BUTTON_ZOOM ) ) || player->AI_RUN;
	float nearWall = 0;
	if( !busy )
	{
		trace_t trace;
		gameLocal.clip.TracePoint( trace, eye, eye + axis[0] * length, MASK_SOLID, player );
		nearWall = smooth( ( 1 - trace.fraction ) * 1.6f );
	}
	state.update( gameLocal.time, g_relaxWeapon.GetBool() && slow() && !busy && nearWall == 0, nearWall, g_weaponLowerTime.GetInteger() );
}

// Rotate the submitted model and its view-space effects around the same pivot.
// Leave the weapon physics, projectile origin and world model untouched.
inline void transform( const idDeclEntityDef* def, bool flashlight, const idVec3& pivot, const idMat3& view,
					   idVec3& origin, idMat3& axis )
{
	if( flashlight || !def || activeWeapon != def || common->IsMultiplayer() || ( !state.low && !state.wall ) ) return;
	const float low = state.low * ( 1 - state.wall );
	const idMat3 rotation = view.Transpose() * idAngles( 8 * low + 4 * state.wall, 7 * low, 0 ).ToMat3() * view;
	origin = pivot + ( origin - pivot ) * rotation - view[2] * ( 1.7f * low + state.wall ) - view[0] * ( 7 * state.wall );
	axis = axis * rotation;
}
}
