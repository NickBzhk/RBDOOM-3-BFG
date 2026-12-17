// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <cstdio>
#include <cstdlib>

// The launcher owns a fresh, zero-filled byte per ID for this process only.
// No Steam credentials, SDK or network access are needed in the engine.
static bool GameplayEventsEnabled()
{
    const char* path = std::getenv( "RBDOOM_GAMEPLAY_EVENTS" );
    return path && *path;
}

static void PublishGameplayAchievement( int id )
{
    const char* path = std::getenv( "RBDOOM_GAMEPLAY_EVENTS" );
    if( !path || !*path || id < 1 || id > 65 )
    {
        return;
    }
    static bool sent[66] = {};
    if( sent[id] )
    {
        return;
    }
    FILE* events = std::fopen( path, "r+b" );
    if( events )
    {
        const bool written = std::fseek( events, id, SEEK_SET ) == 0 && std::fputc( 1, events ) == 1;
        sent[id] = std::fclose( events ) == 0 && written;
    }
}
