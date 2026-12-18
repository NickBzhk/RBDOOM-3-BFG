# Keep Bodies

Build with `-DRBDOOM_KEEP_BODIES=ON`. Game Options → Keep Bodies (`g_keepBodies`, default 0) affects future deaths in single-player. Eligible enemies receive a 3600-second burnaway delay. Scripts can still remove them earlier.

The eligibility check excludes short-lived species and marked bosses, cinematic and resurrection targets. Closing doors burn blocking retained bodies, release collision after 550 ms and remove them after three seconds. This still works if the setting changes after death.

Verify ordinary cleanup with the option off. Enable it, kill a zombie in an open doorway and close the door. Check that the body burns and the door shuts. Also check a save reload, elevator doors and scripted encounters before release.
