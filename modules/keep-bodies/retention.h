#pragma once

namespace retainedBodies
{
inline bool eligible( idAI& actor )
{
	const idDict& args = actor.spawnArgs;
	const idStr type = actor.GetEntityDefName();
	if( type.IcmpPrefix( "monster_zombie_" ) && type.IcmpPrefix( "monster_demon_" ) &&
		type.Icmp( "monster_flying_cacodemon" ) )
	{
		return false;
	}
	if( !type.IcmpPrefix( "monster_demon_trite" ) || !type.IcmpPrefix( "monster_demon_tick" ) ||
		!type.IcmpPrefix( "monster_demon_sentry" ) || args.GetBool( "boss" ) || args.GetBool( "resurrect" ) ||
		args.GetBool( "cinematic" ) || args.GetBool( "scripted" ) || args.GetBool( "harvest_on_death" ) ||
		args.GetBool( "no_drop" ) || args.GetInt( "num_cinematics" ) || *args.GetString( "model_death" ) )
	{
		return false;
	}

	// The Arch-vile can set this directly in the script object without a spawn arg.
	const byte* resurrect = actor.scriptObject.GetVariable( "resurrect", ev_boolean );
	return !resurrect || !*reinterpret_cast<const int*>( resurrect );
}
}
