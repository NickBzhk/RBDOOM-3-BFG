#include "renderParmSet13.inc.hlsl"

#if FOCUS_MSAA
Texture2DMS<float> sceneDepth : register( t3, space0 );
#else
Texture2D<float> sceneDepth : register( t3, space0 );
#endif

// Reconstruct camera-space distance independently of FOV, near plane and output resolution.
float DistanceInMeters( float2 uv )
{
	uint width, height;
#if FOCUS_MSAA
	uint samples;
	sceneDepth.GetDimensions( width, height, samples );
	float depth = sceneDepth.Load( int2( uv * float2( width, height ) ), 0 );
#else
	sceneDepth.GetDimensions( width, height );
	float depth = sceneDepth.Load( int3( uv * float2( width, height ), 0 ) );
#endif
	const float4 clip = float4( uv.x * 2 - 1, 1 - uv.y * 2, depth, 1 );
	const float3 pos = float3( dot( pc.rpModelMatrixX, clip ), dot( pc.rpModelMatrixY, clip ), dot( pc.rpModelMatrixZ, clip ) );
	return 0.0254 * length( pos ) / max( abs( dot( pc.rpModelMatrixW, clip ) ), 0.000001 );
}

Texture2D<float4> sceneColor : register( t0, space0 );
Texture2D<float4> weaponMask : register( t1, space0 );

static const int2 directions[8] =
{
	int2( -1, 0 ), int2( 1, 0 ), int2( 0, -1 ), int2( 0, 1 ),
	int2( -1, -1 ), int2( -1, 1 ), int2( 1, -1 ), int2( 1, 1 )
};

bool IsWeaponPixel( float4 mask )
{
	return mask.r > 0.5 || mask.a < 0.5;
}

// Follow a projected barrel line from the screen edge toward the crosshair.
// Locate the forward silhouette on this line, so shorter weapons use the same curve.
float ShoulderWeight( float2 uv, float2 size )
{
	const float2 offset = uv - 0.5;
	const float radial = 2.0 * max( abs( offset.x ), abs( offset.y ) );
	if( radial <= 0.40 ) return 0.0;
	const float2 ray = offset / radial;
	float lo = 0.0;
	float hi = radial;
	[unroll]
	for( int n = 0; n < 7; ++n )
	{
		float mid = ( lo + hi ) * 0.5;
		int2 pt = int2( ( 0.5 + mid * ray ) * size );
		if( IsWeaponPixel( weaponMask.Load( int3( pt, 0 ) ) ) ) hi = mid;
		else lo = mid;
	}
	// Bound grazing rays so a narrow sliver at the edge cannot become a sharp stripe.
	const float along = ( 1.0 - radial ) / max( 1.0 - hi, 0.20 );
	return 1.0 - smoothstep( 0.10, 0.60, along );
}

float3 BlurStock( int2 pixel, int2 lastPixel, float radius, float3 original )
{
	// Spiral samples approximate a soft disk without sampling across the silhouette.
	float3 color = original;
	float norm = 1.0;
	[unroll]
	for( int i = 0; i < 24; ++i )
	{
		const float angle = i * 2.39996323;
		const float r2 = ( i + 0.5 ) / 24.0;
		const int2 delta = int2( round( float2( cos( angle ), sin( angle ) ) * sqrt( r2 ) * radius ) );
		const int2 tap = clamp( pixel + delta, 0, lastPixel );
		const float weight = IsWeaponPixel( weaponMask.Load( int3( tap, 0 ) ) ) ? 1.0 - r2 : 0.0;
		color += sceneColor.Load( int3( tap, 0 ) ).rgb * weight;
		norm += weight;
	}
	return color / norm;
}

float4 main( float4 position : SV_Position ) : SV_Target0
{
	const int2 pixel = int2( position.xy );
	const float4 mask = weaponMask.Load( int3( pixel, 0 ) );
	const bool onWeapon = IsWeaponPixel( mask );
	if( mask.b > 0.5 || mask.a < 0.5 )
	{
		// Tell ordinary filmic postprocessing to preserve these sharp weapon pixels.
		return float4( sceneColor.Load( int3( pixel, 0 ) ).rgb, 0.25 );
	}

	uint width, height;
	sceneColor.GetDimensions( width, height );
	if( mask.g == 0.0 ) discard;
	const float2 size = float2( width, height );
	const float2 uv = position.xy / size;
	const int2 lastPixel = int2( width, height ) - 1;
	[branch]
	if( onWeapon )
	{
		const float weight = ShoulderWeight( uv, size );
		if( weight <= 0.0 ) discard;
		const float4 original = sceneColor.Load( int3( pixel, 0 ) );
		const float radius = 7.0 * height / 1080.0 * weight;
		const float3 blurred = BlurStock( pixel, lastPixel, radius, original.rgb );
		return float4( lerp( original.rgb, blurred, saturate( mask.g / 0.8 ) * weight ), original.a );
	}

	const float strength = mask.g * smoothstep( 2.0, 10.0, DistanceInMeters( uv ) );
	if( strength == 0.0 ) discard;
	const float radiusAt1080 = 4.5;
	const int radius = max( 1, int( round( radiusAt1080 * height / 1080.0 ) ) );
	const int diagonalRadius = max( 1, int( round( radius * 0.7071 ) ) );

	const float4 original = sceneColor.Load( int3( pixel, 0 ) );
	float3 totalColor = original.rgb * 2.0;
	float totalWeight = 2.0;

	// Keep every tap on its side of the weapon silhouette to avoid color bleeding.
	[unroll]
	for( int i = 0; i < 8; ++i )
	{
		const int2 tap = clamp( pixel + directions[i] * ( i < 4 ? radius : diagonalRadius ), 0, lastPixel );
		const bool tapOnWeapon = IsWeaponPixel( weaponMask.Load( int3( tap, 0 ) ) );
		const float weight = tapOnWeapon == onWeapon ? 1.0 : 0.0;
		totalColor += sceneColor.Load( int3( tap, 0 ) ).rgb * weight;
		totalWeight += weight;
	}

	return float4( lerp( original.rgb, totalColor / totalWeight, strength ), original.a );
}
