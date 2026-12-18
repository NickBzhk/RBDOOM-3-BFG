#pragma once
#include "policy.h"

extern idCVar g_slowWalk;
extern idCVar g_quietCrouch;
extern idCVar g_relaxWeapon;

namespace forkMotion
{
// Only the local single-player marine owns this transient state.
inline Motion state;

inline bool slow()
{
	return state.slow && g_slowWalk.GetBool() && !common->IsMultiplayer();
}

inline bool quiet()
{
	return g_quietCrouch.GetBool() && !common->IsMultiplayer();
}

inline void toggle( const idCmdArgs& )
{
	idPlayer* player = gameLocal.GetLocalPlayer();
	if( player && player->health > 0 && !common->IsMultiplayer() && g_slowWalk.GetBool() &&
		!gameLocal.inCinematic && !gameLocal.InhibitControls() )
	{
		state.slow = !state.slow;
	}
}

inline void pace( idAnimBlend* legs, bool walking )
{
	if( common->IsMultiplayer() || idStr::FindText( legs->AnimName(), "walk", false ) < 0 ) return;
	const float rate = legs->GetPlaybackRate();
	if( walking && slow() && rate == 1.0f ) legs->SetPlaybackRate( gameLocal.time, walkRate );
	else if( ( !walking || !slow() ) && rate == walkRate ) legs->SetPlaybackRate( gameLocal.time, 1.0f );
}

inline void crouchStep( idPlayer& player )
{
	const idMaterial* surface = player.GetPhysics()->GetContact( 0 ).material;
	const char* name = surface ? player.spawnArgs.GetString(
		va( "snd_footstep_%s", gameLocal.sufaceTypeNames[ surface->GetSurfaceType() ] ) ) : "";
	if( !*name ) name = player.spawnArgs.GetString( "snd_footstep" );
	if( !*name ) return;
	const idSoundShader* shader = declManager->FindSound( name );
	if( shader && player.StartSoundShader( shader, SND_CHANNEL_BODY, 0, false, NULL ) && player.GetSoundEmitter() )
	{
		player.GetSoundEmitter()->FadeSound( SND_CHANNEL_BODY, shader->GetParms()->volume - 10.0f, 0 );
	}
}
}
