# Headphone Spatial Audio

Enable `-DRBDOOM_HEADPHONE_AUDIO=ON` for the fork's OpenAL Soft build. Settings → System → Headphone Spatial Audio defaults to enabled. Leaving System after a change restarts the sound subsystem. The archived preference is `s_headphoneHRTF`.

The engine requests HRTF through ALC_SOFT_HRTF at context creation. The device can override the request. When the extension is unavailable or context creation fails, the engine retries with device defaults. No external configuration is written. Disable the build option to return to upstream behavior.

On Apple Silicon, compare the requested and active values in the OpenAL startup log on a fresh profile, after disabling the option and after relaunch. Test fallback on hardware without HRTF separately. Windows and Linux runtime checks are outstanding.
