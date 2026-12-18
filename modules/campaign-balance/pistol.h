// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

namespace campaignBalance
{
inline void pistolTiming( idScriptObject& script, idAnimBlend& blend, const char* animation )
{
	const bool fire = !idStr::Icmp( animation, "fire" );
	if( fire )
	{
		// The script sets next_attack before playAnim and checks it against sys.getTime().
		byte* timer = script.GetVariable( "next_attack", ev_float );
		if( timer )
		{
			const float nextAttack = MS2SEC( gameLocal.realClientTime ) + 0.26f;
			memcpy( timer, &nextAttack, sizeof( nextAttack ) );
		}
	}
	if( fire || !idStr::Icmp( animation, "raise" ) )
	{
		blend.SetPlaybackRate( gameLocal.time, 1.5f );
	}
	else if( !idStr::Icmp( animation, "reload" ) )
	{
		blend.SetPlaybackRate( gameLocal.time, 1.4f );
	}
}
}
