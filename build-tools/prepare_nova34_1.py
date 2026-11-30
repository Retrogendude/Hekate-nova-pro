from pathlib import Path
import shutil
w=Path(__file__).resolve().parent;old=w/'hekate-nova-pro-v34.0.1';p=w/'hekate-nova-pro-v34.1'
assert not p.exists();shutil.copytree(old,p,ignore=shutil.ignore_patterns('build','output','.git','__pycache__'))
def edit(name,old,new):
 f=p/name;s=f.read_text();assert old in s,(name,old);f.write_text(s.replace(old,new))
edit('nyx/nyx_gui/nova_version.h','"34.0.1"','"34.1"')
edit('nyx/nyx_gui/config.h','#define HOME_LAYOUT_CAROUSEL 1','#define HOME_LAYOUT_CAROUSEL 1\n#define HOME_LAYOUT_COLUMNS  2\n#define HOME_LAYOUT_MOSAIC   3\n#define HOME_LAYOUT_PANORAMA 4\n#define HOME_LAYOUT_DOCK     5\n#define HOME_LAYOUT_COUNT    6\n#define HOME_LAYOUT_NORMALIZE(value) ((value) < HOME_LAYOUT_COUNT ? (value) : HOME_LAYOUT_TILES)\n#define HOME_LAYOUT_OPTIONS "Tiles\\nCarousel\\nFive columns\\nMosaic\\nPanorama\\nConsole dock"')
edit('nyx/nyx_gui/config.c','if (n_cfg.home_layout != HOME_LAYOUT_CAROUSEL)','if (n_cfg.home_layout >= HOME_LAYOUT_COUNT)')
edit('nyx/nyx_gui/nyx.c','n_cfg.home_layout = !strcmp(kv->val, "1") ? HOME_LAYOUT_CAROUSEL : HOME_LAYOUT_TILES;',"n_cfg.home_layout = kv->val[0] >= '0' && kv->val[0] < '0' + HOME_LAYOUT_COUNT && !kv->val[1]\n\t\t\t\t\t\t? kv->val[0] - '0' : HOME_LAYOUT_TILES;")
edit('nyx/nyx_gui/frontend/gui_appearance.c','selected == HOME_LAYOUT_CAROUSEL ? selected : HOME_LAYOUT_TILES','HOME_LAYOUT_NORMALIZE(selected)')
edit('nyx/nyx_gui/frontend/gui_appearance.c','appearance_choices(layout_card, "Tiles\\nCarousel", n_cfg.home_layout == HOME_LAYOUT_CAROUSEL ? 1 : 0,\n        2, 24, 104, 1164, 152, AP_LAYOUT, false);','appearance_choices(layout_card, HOME_LAYOUT_OPTIONS, HOME_LAYOUT_NORMALIZE(n_cfg.home_layout),\n        3, 24, 82, 1164, 108, AP_LAYOUT, false);')
edit('nyx/nyx_gui/frontend/gui_nova.h','void nyx_nova_carousel(lv_obj_t *page, lv_action_t activate);','void nyx_nova_carousel(lv_obj_t *page, lv_action_t activate);\nvoid nyx_nova_home_layout(lv_obj_t *page, lv_action_t activate, u32 layout);')
edit('nyx/nyx_gui/frontend/gui.c','else nyx_nova_home(parent, _home_modern_activate);','else if (n_cfg.home_layout >= HOME_LAYOUT_COLUMNS && n_cfg.home_layout < HOME_LAYOUT_COUNT)\n        nyx_nova_home_layout(parent, _home_modern_activate, n_cfg.home_layout);\n    else nyx_nova_home(parent, _home_modern_activate);')
edit('nyx/nyx_gui/frontend/gui.c','HOME_ACTION_EMUMMC, HOME_ACTION_DIAGNOSTIC, HOME_ACTION_COUNT','HOME_ACTION_EMUMMC, HOME_ACTION_DIAGNOSTIC, HOME_ACTION_INSTALLATION, HOME_ACTION_COUNT')
edit('nyx/nyx_gui/frontend/gui.c','\tcase HOME_ACTION_DIAGNOSTIC:','\tcase HOME_ACTION_INSTALLATION:\n\t\treturn nyx_nova_installation_wizard(btn);\n\tcase HOME_ACTION_DIAGNOSTIC:')
edit('nyx/nyx_gui/frontend/gui_nova.c','*nova_home_icons[5], *nova_home_cards[5]','*nova_home_icons[6], *nova_home_cards[6]')
edit('nyx/nyx_gui/frontend/gui_nova.c','for (u32 i = 0; i < 5; ++i) {\n        if(nova_home_icons','for (u32 i = 0; i < ARRAY_SIZE(nova_home_cards); ++i) {\n        if(nova_home_icons')
edit('nyx/nyx_gui/frontend/gui_nova.c','for(u32 i=0;i<5;++i)if(nova_home_cards[i]==frame)','for(u32 i=0;i<ARRAY_SIZE(nova_home_cards);++i)if(nova_home_cards[i]==frame)')
edit('nyx/nyx_gui/frontend/gui_nova.c','for(u32 j=0;j<5;++j)if(nova_home_cards[j])','for(u32 j=0;j<ARRAY_SIZE(nova_home_cards);++j)if(nova_home_cards[j])')
edit('nyx/nyx_gui/frontend/gui_nova.c','static u32 nova_home_selected;','static u32 nova_home_selected;\nstatic void nova_dock_focus(u32 index);')
edit('nyx/nyx_gui/frontend/gui_nova.c','nova_home_selected=i;\n        for','nova_home_selected=i;\n        if(n_cfg.home_layout==HOME_LAYOUT_DOCK&&i<5)nova_dock_focus(i);\n        for')
edit('nyx/nyx_gui/frontend/gui_nova.c','nyx_nova_icon_box(button,"settings-2",18,28,48,false);','nova_home_cards[5]=button;\n    nova_home_icons[5]=nyx_nova_icon_box(button,"settings-2",18,28,48,false);')
edit('nyx/nyx_gui/frontend/gui_nova.c','nyx_nova_selectable(button,button,NULL);\n}\n\nvoid nyx_nova_home','nyx_nova_selectable(button,button,nova_home_icons[5]);\n}\n\nvoid nyx_nova_home')
for name in ('run_build_nova34_0_1','check_nova34_0_1_header'):
 s=(w/(name+'.py')).read_text().replace('34_0_1','34_1').replace('34.0.1','34.1');(w/(name.replace('34_0_1','34_1')+'.py')).write_text(s)
print('Prepared 34.1 and six stable home-layout choices; 34.0.1 retained.')
