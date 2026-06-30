RPR_InsertTrackAtIndex(0, True)
track = RPR_GetTrack(0,0)
RPR_TrackFX_AddByName(track, "VST3i: sforzando (Plogue Art et Technologie, Inc)", False, -1)
RPR_TrackFX_SetPreset(track, 0, "salamander")