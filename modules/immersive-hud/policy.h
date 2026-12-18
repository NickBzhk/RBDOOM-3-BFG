#pragma once

namespace immersive
{
constexpr const char* defaults = "bind MOUSE2 _zoom\nbind H hudPeek\nbind MOUSE3 hudPeek\n";
constexpr float walkScale = 0.70f;
constexpr float mouseScale = 0.85f;
constexpr int holdMs = 1250;
constexpr int fadeMs = 3000;

inline float opacity( int elapsed )
{
	if( elapsed < 0 || elapsed >= holdMs + fadeMs ) return 0.0f;
	if( elapsed <= holdMs ) return 1.0f;
	const float t = float( elapsed - holdMs ) / fadeMs;
	return 1.0f - t * t * ( 3.0f - 2.0f * t );
}

inline float aimFov( float base )
{
	return base * ( 88.0f / 95.0f );
}

inline float poseWeight( float base, float current )
{
	if( base <= 0 || current >= base ) return 0.0f;
	if( current <= aimFov( base ) ) return 1.0f;
	return ( base - current ) / ( base - aimFov( base ) );
}

constexpr int hintDuration = 6000;

inline float hintAlpha( int ms )
{
	if( ms <= 0 || ms >= hintDuration ) return 0.0f;
	if( ms < 180 ) return ms / 180.0f;
	if( ms > hintDuration - 480 ) return ( hintDuration - ms ) / 480.0f;
	return 1.0f;
}
}
