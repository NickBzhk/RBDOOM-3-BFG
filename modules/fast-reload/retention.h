// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

static idCVar com_fastReload( "com_fastReload", "1", CVAR_SYSTEM | CVAR_BOOL,
	"Keep resident level images when restoring a single-player save on the active map" );

static bool CanReuseLevelImages( const idStr& activeMap, const char* requestedMap )
{
	if( !com_fastReload.GetBool() || activeMap.IsEmpty() )
	{
		return false;
	}

	// Match the normalization in ExecuteMapChange. Keep the full map path.
	idStr nextMap( requestedMap );
	nextMap.StripFileExtension();
	return activeMap == nextMap;
}
