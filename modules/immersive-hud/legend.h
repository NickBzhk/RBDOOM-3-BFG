#pragma once
#include "hints.h"
#include "policy.h"
#include "renderer/Font.h"
#ifdef RBDOOM_IMMERSIVE_MOVEMENT
extern idCVar g_slowWalk;
#endif

namespace immersive
{
inline float hintText( idFont* font, const idStr& text, float scale, float x, float y, bool draw )
{
	float width = 0;
	for( int i = 0; i < text.Length(); )
	{
		scaledGlyphInfo_t glyph;
		font->GetScaledGlyph( scale, idStr::UTF8Char( text.c_str(), i ), glyph );
		if( draw && glyph.material && glyph.width > 0 && glyph.height > 0 )
		{
			renderSystem->DrawStretchPic( x + width + glyph.left, y - glyph.top, glyph.width, glyph.height,
										 glyph.s1, glyph.t1, glyph.s2, glyph.t2, glyph.material );
		}
		width += glyph.xSkip;
	}
	return width;
}

inline void drawHint( Hint hint, float alpha )
{
	const bool aim = hint == Hint::Aim;
	const bool walk = hint == Hint::Walk;
	const char* binding = walk ? "slowWalk" : ( aim ? "_zoom" : "hudPeek" );
	const keyBindings_t keys = idKeyInput::KeyBindingsFromBinding( binding, true, true );
	idStr labels[2];
	int count = 0;
	if( !keys.keyboard.IsEmpty() ) labels[count++] = keys.keyboard;
	if( !keys.mouse.IsEmpty() ) labels[count++] = keys.mouse;
	if( !count && !keys.gamepad.IsEmpty() ) labels[count++] = keys.gamepad;
	const char* actionName = walk ? "Toggle slow walk" : ( aim ? "Hold to aim" : "Show HUD" );
	const char* unbound = walk ? "Bind Slow Walk in Controls" : ( aim ? "Bind Aim in Controls" : "Bind Show HUD in Controls" );
	const idStr action = count ? actionName : unbound;

	const float screenW = renderSystem->GetVirtualWidth();
	const float screenH = renderSystem->GetVirtualHeight();
	const float unit = Min( screenH / 720.0f, screenW / 960.0f );
	idFont* font = renderSystem->RegisterFont( "Arial Narrow" );
	const idMaterial* white = declManager->FindMaterial( "_white" );
	const float labelScale = 0.34f * unit;
	const float actionScale = 0.42f * unit;
	float widths[2];
	float width = 24 * unit + hintText( font, action, actionScale, 0, 0, false );
	for( int i = 0; i < count; ++i )
	{
		labels[i].ToUpper();
		widths[i] = Max( 24 * unit, 14 * unit + hintText( font, labels[i], labelScale, 0, 0, false ) );
		width += widths[i] + ( i == 0 ? 10 : 5 ) * unit;
	}

	const float y = screenH * 0.5f;
	float x = screenW - 24 * unit - width;
	auto box = [&]( float left, float w, float h, float radius )
	{
		// Build the short bevels with the existing UI material at any resolution.
		renderSystem->DrawStretchPic( left, y - h/2 + radius, w, h - 2*radius, 0, 0, 1, 1, white );
		for( int sign : { -1, 1 } )
		{
			const float edge = y + sign * h/2;
			const float inset = edge - sign * radius;
			renderSystem->DrawStretchPic( idVec4( left + radius, edge, 0, 0 ), idVec4( left + w - radius, edge, 1, 0 ),
				idVec4( left + w, inset, 1, 1 ), idVec4( left, inset, 0, 1 ), white );
		}
	};
	renderSystem->SetColor4( 0.025f, 0.045f, 0.06f, 0.90f * alpha );
	box( x, width, 42 * unit, 5 * unit );
	x += 10 * unit;
	for( int i = 0; i < count; ++i )
	{
		renderSystem->SetColor4( 0.98f, 0.73f, 0.39f, alpha );
		box( x, widths[i], 24 * unit, 2 * unit );
		renderSystem->SetColor4( 0.05f, 0.07f, 0.09f, alpha );
		const float pad = ( widths[i] - hintText( font, labels[i], labelScale, 0, 0, false ) ) / 2;
		hintText( font, labels[i], labelScale, x + pad, y + 6 * unit, true );
		x += widths[i] + 5 * unit;
	}
	renderSystem->SetColor4( 1, 1, 1, alpha );
	hintText( font, action, actionScale, x + 5 * unit, y + 7 * unit, true );
	renderSystem->SetColor4( 1, 1, 1, 1 );
}

inline void updateHint( idPlayer& player, bool fading )
{
	if( !gameLocal.world || common->IsMultiplayer() || gameLocal.GetLocalPlayer() != &player ) return;
	idDict& state = gameLocal.world->spawnArgs;
	if( playback.active == Hint::None && !state.GetInt( "fork_hint_pending" ) ) return;
	const int now = gameLocal.time;
	if( fading || player.health <= 0 || player.spectating || gameLocal.inCinematic ||
		gameLocal.GetCamera() || player.GetPrivateCameraView() || player.GetInfluenceLevel() ||
		gameLocal.InhibitControls() || console->Active() || common->Dialog().IsDialogActive() ||
		gameLocal.GameState() != GAMESTATE_ACTIVE )
	{
		playback.eligibleSince = playback.lastFrame = -1;
		return;
	}
	if( playback.active == Hint::None )
	{
		// Ignore brief controllable frames between the level load and opening camera.
		if( playback.eligibleSince < 0 ) playback.eligibleSince = now;
		if( now - playback.eligibleSince < 350 ) return;
		playback.active = static_cast<Hint>( state.GetInt( "fork_hint_pending" ) );
		state.Delete( "fork_hint_pending" );
#ifdef RBDOOM_IMMERSIVE_MOVEMENT
		if( playback.active == Hint::Hud && g_slowWalk.GetBool() )
		{
			state.SetInt( "fork_hint_pending", static_cast<int>( Hint::Walk ) );
		}
		else if( playback.active == Hint::Walk && !g_slowWalk.GetBool() )
		{
			playback = {};
			return;
		}
#endif
		state.SetBool( "fork_hint_shown", true );
	}
	if( playback.lastFrame >= 0 ) playback.elapsed += Max( 0, now - playback.lastFrame );
	playback.lastFrame = now;
	if( playback.elapsed >= hintDuration )
	{
		playback = {};
		return;
	}
	drawHint( playback.active, hintAlpha( playback.elapsed ) );
}
}
