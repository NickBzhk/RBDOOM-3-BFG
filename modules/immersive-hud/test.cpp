#include "policy.h"
#include <cassert>
#include <cmath>
#include <cstring>

int main()
{
	using namespace immersive;
	assert( hintAlpha( -1 ) == 0 );
	assert( hintAlpha( 0 ) == 0 );
	assert( hintAlpha( 90 ) == 0.5f );
	assert( hintAlpha( 180 ) == 1 );
	assert( hintAlpha( hintDuration - 480 ) == 1 );
	assert( hintAlpha( hintDuration - 240 ) == 0.5f );
	assert( hintAlpha( 6000 ) == 0 );
	assert( hintAlpha( 6001 ) == 0 );
	assert( opacity( -1 ) == 0.0f );
	assert( opacity( 0 ) == 1.0f );
	assert( opacity( 1250 ) == 1.0f );
	assert( opacity( 2750 ) == 0.5f );
	assert( opacity( 4250 ) == 0.0f );
	for( int ms = 1; ms <= 4300; ++ms )
	{
		assert( opacity( ms ) <= opacity( ms - 1 ) );
	}
	assert( std::fabs( aimFov( 95 ) - 88 ) < 0.001f );
	assert( poseWeight( 95, 95 ) == 0 );
	assert( poseWeight( 95, 91.5f ) == 0.5f );
	assert( poseWeight( 95, 88 ) == 1 );
	assert( poseWeight( 95, 70 ) == 1 );
	assert( poseWeight( 95, 110 ) == 0 );
	assert( std::strstr( defaults, "bind MOUSE2 _zoom\n" ) );
	assert( std::strstr( defaults, "bind H hudPeek\n" ) );
	assert( std::strstr( defaults, "bind MOUSE3 hudPeek\n" ) );
}
