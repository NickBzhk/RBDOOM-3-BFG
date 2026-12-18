#pragma once

extern idCVar s_headphoneHRTF;

namespace headphone
{
inline ALCcontext* createContext( ALCdevice* device )
{
#ifdef ALC_HRTF_SOFT
	if( alcIsExtensionPresent( device, "ALC_SOFT_HRTF" ) )
	{
		const ALCint attributes[] = { ALC_HRTF_SOFT, s_headphoneHRTF.GetBool() ? ALC_TRUE : ALC_FALSE, 0 };
		ALCcontext* context = alcCreateContext( device, attributes );
		if( context )
		{
			ALCint enabled = ALC_FALSE;
			alcGetIntegerv( device, ALC_HRTF_SOFT, 1, &enabled );
			common->Printf( "Headphone HRTF requested %d, active %d. ", int( s_headphoneHRTF.GetBool() ), enabled );
			return context;
		}
		alcGetError( device );
	}
#endif
	common->Printf( "HRTF control unavailable. Using device defaults. " );
	return alcCreateContext( device, NULL );
}
}
