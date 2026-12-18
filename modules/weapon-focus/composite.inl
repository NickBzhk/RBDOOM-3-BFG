/*
==================
idRenderBackend::DrawWeaponDefocus
==================
*/
void idRenderBackend::DrawWeaponDefocus( const viewDef_t& scene )
{
	if( scene.isSubview || scene.renderView.viewID == 0 )
	{
		return;
	}

	const auto isWeaponSurface = []( const drawSurf_t* surf )
	{
		const materialCoverage_t coverage = surf->material->Coverage();
		return idMath::Fabs( surf->space->weaponDefocus ) >= 1.0f / 255.0f &&
			   !surf->space->isGuiSurface &&
			   ( coverage == MC_OPAQUE || ( coverage == MC_PERFORATED && surf->space->weaponDefocus < 0.0f ) );
	};

	int firstWeaponSurface = 0;
	while( firstWeaponSurface < scene.numDrawSurfs && !isWeaponSurface( scene.drawSurfs[firstWeaponSurface] ) )
	{
		++firstWeaponSurface;
	}
	if( firstWeaponSurface == scene.numDrawSurfs )
	{
		return;
	}

	renderLog.OpenBlock( "Render_WeaponDefocus", colorBlue );

	// SMAA no longer needs these targets. Use its edge buffer as a mask and its blend
	// buffer as a read-only copy of the scene, so the composite can write back to LDR.
	const float defocus = scene.drawSurfs[firstWeaponSurface]->space->weaponDefocus;
	const float sceneBlur = Max( -defocus, 0.0f );
	const float weaponBlur = Max( defocus, 0.0f );

	// Red identifies opaque weapon pixels and green stores each region's blur.
	// The alpha-tested reload surfaces use zero alpha to mark their visible fragments.
	globalFramebuffers.smaaEdgesFBO->Bind();
	GL_Clear( true, false, false, 0, 0.0f, sceneBlur, 0.0f, 1.0f );
	const uint64 maskState = GLS_DEPTHMASK | GLS_DEPTHFUNC_ALWAYS | GLS_CULL_TWOSIDED;

	currentSpace = NULL;
	for( int surfNum = firstWeaponSurface; surfNum < scene.numDrawSurfs; ++surfNum )
	{
		const drawSurf_t* surf = scene.drawSurfs[surfNum];
		if( !isWeaponSurface( surf ) )
		{
			continue;
		}

		if( surf->space != currentSpace )
		{
			RB_SetMVP( surf->space->unjitteredMVP );
			currentSpace = surf->space;
		}

		if( surf->material->Coverage() == MC_PERFORATED )
		{
			GL_State( maskState | GLS_COLORMASK | GLS_SRCBLEND_ZERO | GLS_DSTBLEND_ZERO );
			RB_SetVertexColorParms( SVC_IGNORE );
			const float* regs = surf->shaderRegisters;
			for( int stage = 0; stage < surf->material->GetNumStages(); ++stage )
			{
				const shaderStage_t* alphaStage = surf->material->GetStage( stage );
				if( !alphaStage->hasAlphaTest || regs[alphaStage->conditionRegister] == 0.0f ||
					regs[alphaStage->color.registers[3]] <= 0.0f )
				{
					continue;
				}

				if( surf->jointCache )
				{
					renderProgManager.BindShader_TextureVertexColorSkinned();
				}
				else
				{
					renderProgManager.BindShader_TextureVertexColor();
				}

				GL_Color( 0.0f, 0.0f, 0.0f, regs[alphaStage->color.registers[3]] );
				const idVec4 alphaTest( regs[alphaStage->alphaTestRegister] );
				SetFragmentParm( RENDERPARM_ALPHA_TEST, alphaTest.ToFloatPtr() );
				GL_SelectTexture( 0 );
				alphaStage->texture.image->Bind();
				PrepareStageTexturing( alphaStage, surf );
				DrawElementsWithCounters( surf );
				FinishStageTexturing( alphaStage, surf );
			}
			SetFragmentParm( RENDERPARM_ALPHA_TEST, vec4_zero.ToFloatPtr() );
			continue;
		}

		GL_State( maskState | GLS_SRCBLEND_ONE | GLS_DSTBLEND_ZERO );
		GL_Color( 1.0f, weaponBlur, sceneBlur > 0.0f ? 1.0f : 0.0f, 1.0f );
		if( surf->jointCache )
		{
			renderProgManager.BindShader_ColorSkinned();
		}
		else
		{
			renderProgManager.BindShader_Color();
		}
		DrawElementsWithCounters( surf );
	}

	BlitParameters blitParms;
	blitParms.sourceTexture = globalImages->ldrImage->GetTextureHandle();
	blitParms.targetFramebuffer = globalFramebuffers.smaaBlendFBO->GetApiObject();
	blitParms.targetViewport = nvrhi::Viewport( renderSystem->GetWidth(), renderSystem->GetHeight() );
	commonPasses.BlitTexture( commandList, blitParms, &bindingCache );

	globalFramebuffers.ldrFBO->Bind();
	GL_SelectTexture( 0 );
	globalImages->smaaBlendImage->Bind();
	GL_SelectTexture( 1 );
	globalImages->smaaEdgesImage->Bind();

	GL_State( maskState | GLS_SRCBLEND_ONE | GLS_DSTBLEND_ZERO );
	GL_Color( 1.0f, 1.0f, 1.0f, 1.0f );
	GL_SelectTexture( 2 );
	globalImages->blackImage->Bind();
	GL_SelectTexture( 3 );
	globalImages->currentDepthImage->Bind();
	SetVertexParms( RENDERPARM_MODELMATRIX_X, scene.unprojectionToCameraRenderMatrix[0], 4 );
	renderProgManager.BindShader_WeaponDefocus( R_GetMSAASamples() > 1 );
	DrawElementsWithCounters( &unitSquareSurface );

	currentSpace = NULL;
	renderLog.CloseBlock();
}
