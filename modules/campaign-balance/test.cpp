// SPDX-License-Identifier: GPL-3.0-or-later
#include <cassert>
#include <cstring>
#include <initializer_list>

// The fixtures use the canonical lower-case ammo names.
struct idStr
{
	static int Icmp( const char* a, const char* b ) { return std::strcmp( a, b ); }
};
#include "rules.h"

int main()
{
	using namespace campaignBalance;
	const int marine[] = { 18, 42, 8, 16, 38, 57, 7, 15, 38, 63, 60, 5, 3, 6, 8, 23, 38, 4 };
	static_assert( sizeof( marine ) / sizeof( int ) == sizeof( pickups ) / sizeof( Pickup ), "Missing pickup case" );
	int i = 0;
	for( const auto& pickup : pickups )
	{
		const Amount q = pickup.quantity;
		for( int input : { q.retail, q.hard } )
		{
			assert( q.forSkill( 0, input ) == q.retail );
			assert( q.forSkill( 1, input ) == marine[i] );
			assert( q.forSkill( 2, input ) == q.hard );
			assert( q.forSkill( 3, input ) == q.hard );
		}
		assert( q.forSkill( 2, 0 ) == 0 );
		assert( q.forSkill( 3, 99 ) == 99 );
		++i;
	}
	const int shells[] = { 320, 214, 107, 107 };
	const int bullets[] = { 360, 240, 120, 120 };
	for( int skill = 0; skill < 4; ++skill )
	{
		assert( reserve( "ammo_shells", skill, 320 ) == shells[skill] );
		assert( reserve( "ammo_bullets", skill, 360 ) == bullets[skill] );
		assert( reserve( "ammo_bullets", skill, 45 ) == 45 );
		assert( reserve( "ammo_cells", skill, 500 ) == 500 );
	}
}
