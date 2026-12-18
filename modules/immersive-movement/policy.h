#pragma once

namespace forkMotion
{
constexpr float walkRate = 0.65f;
constexpr float crouchDistance = 48.0f;

inline float smooth( float t )
{
	if( t <= 0 ) return 0;
	if( t >= 1 ) return 1;
	return t * t * ( 3 - 2 * t );
}

struct Motion
{
	bool slow = false;
	float stride = 0;
	int lastPose = -1;
	int idleSince = -1;
	float low = 0;
	float wall = 0;

	bool step( float distance )
	{
		stride += distance;
		if( stride < crouchDistance ) return false;
		stride -= crouchDistance;
		return true;
	}

	void update( int now, bool relax, float obstruction, int seconds = 5 )
	{
		const int elapsed = lastPose < 0 || now < lastPose ? 0 : now - lastPose;
		lastPose = now;
		if( !relax ) idleSince = -1;
		else if( idleSince < 0 ) idleSince = now;
		const float target = relax ? smooth( ( now - idleSince - 2000 ) / ( seconds * 1000.0f ) ) : 0;
		low = target < low && low - target > elapsed / 160.0f ? low - elapsed / 160.0f : target;
		wall += ( obstruction - wall ) * ( elapsed >= 100 ? 1.0f : elapsed / 100.0f );
	}
};
}
