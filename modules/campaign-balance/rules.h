// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

namespace campaignBalance
{
struct Amount
{
	int retail;
	int hard;

	int forSkill( int skill, int current ) const
	{
		// Recognize both retail and HD data without rescaling authored overrides.
		if( current != retail && current != hard ) return current;
		if( skill == 1 ) return ( retail + hard + 1 ) / 2;
		return skill >= 2 ? hard : retail;
	}
};

inline int reserve( const char* ammo, int skill, int current )
{
	if( !idStr::Icmp( ammo, "ammo_shells" ) ) return Amount{ 320, 107 }.forSkill( skill, current );
	if( !idStr::Icmp( ammo, "ammo_bullets" ) ) return Amount{ 360, 120 }.forSkill( skill, current );
	return current;
}

struct Pickup
{
	const char* type;
	const char* stat;
	Amount quantity;
};

static const Pickup pickups[] =
{
	{ "ammo_bullets_small", "ammo_bullets", { 24, 12 } },
	{ "ammo_bullets_large", "ammo_bullets", { 48, 36 } },
	{ "ammo_shells_small", "ammo_shells", { 12, 4 } },
	{ "ammo_shells_large", "ammo_shells", { 24, 8 } },
	{ "ammo_clip_small", "ammo_clip", { 60, 15 } },
	{ "ammo_clip_large", "ammo_clip", { 90, 23 } },
	{ "ammo_grenade_small", "ammo_grenades", { 8, 5 } },
	{ "ammo_rockets_large", "ammo_rockets", { 20, 10 } },
	{ "ammo_cells_small", "ammo_cells", { 50, 25 } },
	{ "ammo_cells_large", "ammo_cells", { 75, 50 } },
	{ "ammo_belt_small", "ammo_belt", { 90, 30 } },
	{ "ammo_bfg_small", "ammo_bfg", { 6, 4 } },
	{ "weapon_shotgun", "ammo_shells", { 4, 2 } },
	{ "weapon_shotgun_double", "ammo_shells", { 8, 4 } },
	{ "weapon_machinegun", "ammo_clip", { 10, 5 } },
	{ "weapon_chaingun", "ammo_belt", { 30, 15 } },
	{ "item_armor_security", "armor", { 50, 25 } },
	{ "item_armor_shard", "armor", { 5, 3 } }
};
}
