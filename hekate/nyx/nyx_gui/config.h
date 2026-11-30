/*
 * Copyright (c) 2018-2025 CTCaer
 *
 * This program is free software; you can redistribute it and/or modify it
 * under the terms and conditions of the GNU General Public License,
 * version 2, as published by the Free Software Foundation.
 *
 * This program is distributed in the hope it will be useful, but WITHOUT
 * ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
 * FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License for
 * more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>.
 */

#ifndef _CONFIG_H_
#define _CONFIG_H_

#include <bdk.h>

#include "hos/hos.h"

typedef struct _hekate_config
{
	// Non-volatile config.
	u32 autoboot;
	u32 autoboot_list;
	u32 bootwait;
	u32 noticker;
	u32 backlight;
	u32 autohosoff;
	u32 autonogc;
	u32 updater2p;
	u32 bootprotect;
	// Global temporary config.
	bool t210b01;
	bool devmode;
	bool emummc_force_disable;
	bool rcm_patched;
	bool autorcm_enabled;
	u32  errors;
	hos_eks_mbr_t *eks;
} hekate_config;

#define HOME_LAYOUT_TILES    0
#define HOME_LAYOUT_CAROUSEL 1
#define HOME_LAYOUT_COLUMNS  2
#define HOME_LAYOUT_MOSAIC   3
#define HOME_LAYOUT_PANORAMA 4
#define HOME_LAYOUT_DOCK     5
#define HOME_LAYOUT_COUNT    6
#define HOME_LAYOUT_NORMALIZE(value) ((value) < HOME_LAYOUT_COUNT ? (value) : HOME_LAYOUT_TILES)
#define HOME_LAYOUT_OPTIONS "Tiles\nCarousel\nFive columns\nMosaic\nPanorama\nConsole dock"

typedef struct _nyx_config
{
	u32 theme_bg; // COLOR_BG_BASE_MIN - COLOR_BG_BASE_MAX.
	u32 theme_color;
	u32 entries_5_col;
	u32 timeoffset;
	u32 timedst;
	u32 home_screen;
	u32 verification;
	u32 ums_emmc_rw;
	u32 jc_disable;
	u32 jc_force_right;
	u32 bpmp_clock;
	u32 home_layout; // Appended: keep all previous field offsets unchanged.
	u32 language; // Appended: UI locale, persisted independently of home layout.
	char font_file[64]; // Empty selects the embedded font; basename under /fonts.
	u32 font_size; // 20..36 px, even values.
	u32 background_effect; // 0 none, 1 waves, 2 particles, 3 aurora.
	u32 background_speed; // 1 slow, 2 normal, 3 fast.
	u32 background_opacity; // 10..50 percent.
	u32 nova_halo; // Nova selected-tile white sheen, 0 off / 1 on.
	u32 nova_text_color; // Independent 24-bit RGB colors, appended for compatibility.
	u32 nova_border_color;
	u32 nova_reflection_color;
	u32 nova_halo_color1, nova_halo_color2;
	u32 nova_menu_opacity; // 0..100, panel background only; text stays opaque.
	u32 nova_icon_opacity; // 0..100, icon background only; glyph stays opaque.
	char wallpaper_file[64]; // Safe BMP basename under /wallpapers; empty = none.
	u32 nova_logo_color; // Independent alpha-mask tint, RGB24.
	u32 nova_icon_color;
	u32 nova_selection_color; // Selected card background, RGB24.
	char launch_image[64]; // Optional BMP for the Launch tile only, under /wallpapers.
	u32 boot_logo_color; // Independent splash emblem tint, RGB24.
	u32 boot_bar_color; // Independent splash progress tint, RGB24.
	u32 tv_auto; // Appended: automatic official dock detection, off by default.
	u32 tv_keep_screen; // 1 keeps LCD visible; 0 blanks it after TV initialization.
} nyx_config;

extern hekate_config h_cfg;
extern nyx_config n_cfg;

void set_default_configuration();
void set_nyx_default_configuration();
int create_config_entry();
int create_nyx_config_entry(bool force_unmount);
bool nyx_appearance_key(const char *key, const char *value);
void nyx_sanitize_appearance(void);

#endif /* _CONFIG_H_ */
