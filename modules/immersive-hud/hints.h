#pragma once

namespace immersive
{
enum class Hint { None, Hud, Aim, Walk };

inline bool onMap( const char* expected )
{
	idStr map = gameLocal.GetMapName();
	map.BackSlashesToSlashes();
	map.StripFileExtension();
	map.StripLeading( "maps/" );
	return map.Icmp( expected ) == 0;
}

// This dictionary is saved with the current level. Old saves have no pending hint.
inline void queueHint( Hint hint )
{
	if( !gameLocal.world || common->IsMultiplayer() )
	{
		return;
	}
	if( ( hint == Hint::Hud && onMap( "game/mars_city1" ) ) ||
			( hint == Hint::Aim && onMap( "game/mc_underground" ) ) )
	{
		idDict& state = gameLocal.world->spawnArgs;
		if( !state.GetBool( "fork_hint_shown" ) )
		{
			state.SetInt( "fork_hint_pending", static_cast<int>( hint ) );
		}
	}
}

struct HintPlayback
{
	Hint active = Hint::None;
	int eligibleSince = -1;
	int elapsed = 0;
	int lastFrame = -1;
};

inline HintPlayback playback;
}
