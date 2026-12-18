#include "policy.h"
#include <cassert>
#include <initializer_list>

int main()
{
	using namespace forkMotion;
	for( int seconds : { 1, 4, 5, 10 } )
	{
		Motion test;
		test.update( 0, true, 0, seconds );
		test.update( 2000 + seconds * 500, true, 0, seconds );
		assert( test.low == 0.5f );
		test.update( 2000 + seconds * 1000, true, 0, seconds );
		assert( test.low == 1.0f );
	}
	Motion m;
	for( int i = 1; i <= 96; ++i ) assert( m.step( 1 ) == ( i % 48 == 0 ) );
	m.update( 0, true, 0 );
	m.update( 2000, true, 0 );
	assert( m.low == 0 );
	m.update( 4500, true, 0 );
	assert( m.low == 0.5f );
	m.update( 7000, true, 0 );
	assert( m.low == 1 );
	m.update( 7080, false, 0 );
	assert( m.low == 0.5f );
	m.update( 7160, false, 0 );
	assert( m.low == 0 );
	m.update( 7260, false, 1 );
	assert( m.wall == 1 && !m.low );
	m.update( 7360, true, 0 );
	assert( !m.wall && !m.low );
}
