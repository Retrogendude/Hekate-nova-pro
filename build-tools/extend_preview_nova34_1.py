from pathlib import Path
w=Path(__file__).resolve().parent;f=w/'render_lvgl_preview_nova34_1.py';s=f.read_text()
helpers=r'''
static u32 layout_clicked,layout_calls;
static lv_res_t record_home_click(lv_obj_t*button){layout_clicked=lv_obj_get_free_num(button);layout_calls++;return LV_RES_OK;}
static void verify_new_home(lv_obj_t*root){
 if(n_cfg.home_layout<HOME_LAYOUT_COLUMNS)return;
 u32 count=n_cfg.home_layout==HOME_LAYOUT_MOSAIC?6:5;
 for(u32 i=0;i<count;i++){
  lv_obj_t*card=nova_home_cards[i];assert(card&&nova_home_icons[i]);
  lv_area_t bounds;lv_obj_get_coords(card,&bounds);assert(bounds.x1>=34&&bounds.x2<1246&&bounds.y1>=216&&bounds.y2<656);
  for(lv_obj_t*a=lv_obj_get_child(card,NULL);a;a=lv_obj_get_child(card,a)){
   if(!type_is(a,"lv_label"))continue;lv_area_t aa;lv_obj_get_coords(a,&aa);
   assert(aa.x1>=bounds.x1&&aa.x2<=bounds.x2&&aa.y1>=bounds.y1&&aa.y2<=bounds.y2);
   for(lv_obj_t*b=lv_obj_get_child(card,NULL);b;b=lv_obj_get_child(card,b))if(a!=b&&type_is(b,"lv_label")){
    lv_area_t bb;lv_obj_get_coords(b,&bb);assert(aa.x2<bb.x1||bb.x2<aa.x1||aa.y2<bb.y1||bb.y2<aa.y1);
   }
  }
  for(u32 j=0;j<i;j++){
   lv_area_t other;lv_obj_get_coords(nova_home_cards[j],&other);
   assert(bounds.x2<other.x1||other.x2<bounds.x1||bounds.y2<other.y1||other.y2<bounds.y1);
  }
 }
 if(n_cfg.home_layout==HOME_LAYOUT_COLUMNS)for(u32 i=1;i<5;i++){
  assert(lv_obj_get_width(nova_home_cards[i])==lv_obj_get_width(nova_home_cards[0]));
  assert(lv_obj_get_height(nova_home_cards[i])==lv_obj_get_height(nova_home_cards[0]));
  assert(lv_obj_get_y(nova_home_cards[i])==lv_obj_get_y(nova_home_cards[0]));
 }
 assert(lv_page_get_sb_mode(root)==LV_SB_MODE_OFF&&!lv_obj_get_drag(lv_page_get_scrl(root)));
 for(u32 i=0;i<count;i++){
  lv_action_t original=n_cfg.home_layout==HOME_LAYOUT_DOCK?nova_dock_choose:_home_modern_activate;
  lv_obj_t*button=find_action(nova_home_cards[i],original);assert(button&&lv_obj_get_free_num(button)==i);
  if(n_cfg.home_layout==HOME_LAYOUT_DOCK){
   preview_click(button);assert(home_dock.selected==i&&lv_obj_get_free_num(home_dock.open)==i);
   assert(!strcmp(lv_label_get_text(home_dock.title),nyx_tr(nova_reference_home[i].title)));
   for(u32 j=0;j<5;j++)assert(lv_obj_get_hidden(home_dock.art[j])==(j!=i));
   unsigned calls=layout_calls;lv_btn_set_action(home_dock.open,LV_BTN_ACTION_CLICK,record_home_click);
   preview_click(home_dock.open);assert(layout_calls==calls+1&&layout_clicked==i);
   lv_btn_set_action(home_dock.open,LV_BTN_ACTION_CLICK,_home_modern_activate);
  }else{
   unsigned calls=layout_calls;lv_btn_set_action(button,LV_BTN_ACTION_CLICK,record_home_click);
   preview_click(button);assert(layout_calls==calls+1&&layout_clicked==i);
   lv_btn_set_action(button,LV_BTN_ACTION_CLICK,original);
  }
 }
 if(n_cfg.home_layout!=HOME_LAYOUT_MOSAIC)assert(find_action(nova_home_cards[5],nyx_nova_installation_wizard));
 nyx_nova_home_focus(nova_home_cards[0]);
 printf("PASS: layout %u actual touch routes, full-card bounds, non-overlap and fixed page; %u actions\n",n_cfg.home_layout,count);
}
'''
at='int main(int argc,char**argv){';assert at in s;s=s.replace(at,helpers+'\n'+at)
at='printf("PASS UI %s language=%s size=%s tab=%s controls=%u\\n",argv[3],argv[4],argv[5],argv[6],geometry_checks);'
assert at in s;s=s.replace(at,'if(!strcmp(argv[3],"home"))verify_new_home(root);\n'+at)
at='if(!strcmp(argv[3],"appearance")){\n u32 language='
insert='''if(!strcmp(argv[3],"appearance")){
 u32 saved_layout=n_cfg.home_layout;
 for(u32 i=0;i<HOME_LAYOUT_COUNT;i++){
  lv_obj_t*choice=find_choice(root,AP_LAYOUT,i);assert(choice);
  lv_btn_get_action(choice,LV_BTN_ACTION_CLICK)(choice);
  assert(appearance_pending.home_layout==i&&n_cfg.home_layout==saved_layout);
 }
 appearance_set_selection(AP_LAYOUT,saved_layout);
 u32 language='''
assert at in s;s=s.replace(at,insert)
at="    obj=directory/(p.stem+'.o')\n    result="
assert at in s;s=s.replace(at,"    obj=directory/(p.stem+'.o')\n    if '--reuse-lvgl' in sys.argv and p!=directory/'preview.c' and obj.exists(): return obj\n    result=")
f.write_text(s)
print('Added real touch routing, equal columns, all six pending selections and card overlap checks.')
