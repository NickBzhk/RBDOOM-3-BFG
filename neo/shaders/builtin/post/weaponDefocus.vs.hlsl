float4 main( float4 position : POSITION ) : SV_Position
{
	return float4( position.x, -position.y, position.zw );
}
