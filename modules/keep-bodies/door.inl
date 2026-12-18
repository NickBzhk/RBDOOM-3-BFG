/*
=====================
idAI::BurnDoorObstruction
=====================
*/
bool idAI::BurnDoorObstruction()
{
	if( health > 0 || !AI_DEAD || IsHidden() || !spawnArgs.GetBool( "fork_retainedBody" ) )
	{
		return false;
	}
	const int releaseTime = spawnArgs.GetInt( "hd_doorBurnReleaseTime", "-1" );
	if( gibbed || ( releaseTime >= 0 && gameLocal.time >= releaseTime ) )
	{
		// Release the door after the effect has been visible in the opening.
		GetPhysics()->SetContents( 0 );
		GetPhysics()->SetClipMask( 0 );
		GetPhysics()->UnlinkClip();
		GetPhysics()->PutToRest();
		UnlinkCombat();
		return true;
	}
	if( releaseTime >= 0 )
	{
		return true;
	}

	spawnArgs.SetInt( "hd_doorBurnReleaseTime", gameLocal.time + 550 );
	fl.takedamage = false;
	gameLocal.DPrintf( "Door obstruction burn started for %s\n", name.c_str() );
	Event_Burn();
	if( !spawnArgs.MatchPrefix( "smoke_burnParticleSystem" ) )
	{
		// Zombie models can have a burn material without their own smoke emitter.
		idDict args;
		args.Set( "model", "burn_imp.prt" );
		args.Set( "solid", "0" );
		args.SetVector( "origin", GetPhysics()->GetAbsBounds().GetCenter() );
		idEntity* smoke = gameLocal.SpawnEntityType( idFuncEmitter::Type, &args );
		if( smoke )
		{
			smoke->PostEventSec( &EV_Remove, 3.0f );
		}
	}
	if( spawnArgs.GetString( "snd_burn" )[0] )
	{
		StartSound( "snd_burn", SND_CHANNEL_BODY, 0, false, NULL );
	}
	else
	{
		const idSoundShader* sound = declManager->FindSound( "monster_demon_tick_burn", false );
		if( sound )
		{
			StartSoundShader( sound, SND_CHANNEL_BODY, 0, false, NULL );
		}
	}
	PostEventSec( &EV_Remove, 3.0f );
	return true;
}
