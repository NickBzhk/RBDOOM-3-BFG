// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <cerrno>
#include <dirent.h>
#include <sys/stat.h>
#include <unistd.h>

static idCVar fs_fastLookup( "fs_fastLookup", "1", CVAR_SYSTEM | CVAR_BOOL,
	"Compare file names before querying metadata on POSIX read misses" );

// Exact opens take priority. Only the last component is case-insensitive,
// matching the original ListOSFiles fallback without querying every sibling.
static FILE* OpenCaseVariant( const char* path, bool debug )
{
	const char* leaf = strrchr( path, '/' );
	if( !leaf || !leaf[1] )
	{
		return NULL;
	}

	idStr directory( path, 0, static_cast<int>( leaf - path + 1 ) );
#ifdef _PC_CASE_SENSITIVE
	// Query the containing directory, since mods can live on other volumes.
	// If the filesystem already matched case, a second search cannot help.
	errno = 0;
	const long sensitive = pathconf( directory.c_str(), _PC_CASE_SENSITIVE );
	if( sensitive == 0 || ( sensitive == -1 && errno == ENOENT ) )
	{
		return NULL;
	}
#endif
	DIR* entries = opendir( directory.c_str() );
	if( !entries )
	{
		return NULL;
	}

	FILE* result = NULL;
	while( dirent* entry = readdir( entries ) )
	{
		if( idStr::Icmp( entry->d_name, leaf + 1 ) != 0 )
		{
			continue;
		}
		const idStr candidate = directory + entry->d_name;
		struct stat info;
		if( stat( candidate.c_str(), &info ) == 0 && S_ISREG( info.st_mode ) )
		{
			result = fopen( candidate.c_str(), "rb" );
			if( result )
			{
				if( debug )
				{
					common->Printf( "idFileSystemLocal::OpenFileRead: changed %s to %s\n", path, candidate.c_str() );
				}
				break;
			}
		}
	}
	closedir( entries );
	return result;
}
