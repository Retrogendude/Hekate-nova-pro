"""Actual drawing/presentation/maintenance functions; simulated display engines.

Checks completed progress frames, not physical HDMI timing or picture quality.
No physical storage or TV hardware is exercised.
"""
from pathlib import Path
import re, subprocess, json, hashlib
w=Path(__file__).resolve().parent;p=w/'hekate-nova-pro-v34.1';d=w/'nova34_1-tv-tests'
def fn(s,name):
    m=re.search(r'^(?:static )?(?:void|int|bool) '+name+r'\([^;{}]*\)\s*\n\{',s,re.M);assert m,name
    a=s.index('{',m.start());i=a+1;depth=1
    while depth:depth+=(s[i]=='{')-(s[i]=='}');i+=1
    return s[m.start():i]
gui=(p/'nyx/nyx_gui/frontend/gui.c').read_text();tv=(p/'nyx/nyx_gui/frontend/gui_tv.c').read_text();gfx=(p/'nyx/nyx_gui/gfx/gfx.c').read_text()
c=r'''
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t u32;typedef uint32_t lv_color_t;
typedef struct{u32 last_run,period;void(*task)(void*);void*param;}lv_task_t;
typedef struct{lv_task_t*tasks[2];}system_maintenance_tasks_t;
static system_maintenance_tasks_t system_tasks;
static u32 ui[1280*720],patch[600*32],phase,percent,frame,clean,rotate,flushes,services,now;
static bool diagnostics_suspended,display_frame_dirty,display_frame_ready,disp_init_done=true;
static struct{bool mirrored;u32*fb;int dirty_first,dirty_last;}tv;
#define NYX_FB2_ADDRESS ((uintptr_t)ui)
#define BPMP_MMU_MAINT_CLEAN_WAY 17
static void bpmp_mmu_maintenance(u32 op,bool force){assert(op==17&&!force);clean++;}
static void gui_bluetooth_draw_poll(void){}
static void gui_bluetooth_poll_fast(void){}
static void vic_wait_idle_poll(void(*f)(void)){}
static void lv_flush_ready(void){flushes++;}
static void vic_compose_poll(void(*f)(void)){assert(clean==rotate+1);rotate++;}
static void _nyx_disp_init(void){assert(clean==rotate+1);rotate++;}
static u32 lv_tick_get(void){return now;}
static u32 lv_tick_elaps(u32 t){return now-t;}
static void gui_tv_service(void){services++;}
'''
c+='\n'.join((fn(gfx,'gfx_set_rect_pitch'),fn(tv,'gui_tv_dirty'),fn(tv,'gui_tv_present'),fn(gui,'_disp_fb_flush'),fn(gui,'_disp_fb_present')))
c+=r'''
static void lv_refr_now(void){
 u32 color=(phase<<16)|percent;
 for(u32 i=0;i<600*32;i++)patch[i]=color;
 _disp_fb_flush(100,300,699,331,patch); // bar split across 16-line chunks
 _disp_fb_flush(720,300,799,331,patch); // percentage
 _disp_fb_flush(100,200,399,215,patch); // phase text
 _disp_fb_present(0,0);frame++;
}
'''+fn(gui,'manual_system_maintenance')+r'''
int main(void){
 tv.mirrored=true;tv.fb=ui;tv.dirty_first=720;tv.dirty_last=-1;
 const u32 *hdmi=tv.fb;
 /* Partition validation, backup, format, restore, tables, then BOOT0,
  * BOOT1, main eMMC and copy verification. Never run lv_task_handler. */
 for(phase=1;phase<=9;phase++)for(percent=0;percent<=100;percent++){
   now+=20;manual_system_maintenance(true);
   u32 color=(phase<<16)|percent;
   assert(hdmi[300*1280+100]==color&&hdmi[331*1280+699]==color);
   assert(hdmi[300*1280+720]==color&&hdmi[215*1280+399]==color);
   assert(clean==frame&&rotate==frame&&services==frame&&flushes==3*frame);
   assert(!display_frame_dirty&&tv.dirty_first==720&&tv.dirty_last==-1);
 }
 u32 before=clean;_disp_fb_present(0,0);gui_tv_present();assert(clean==before);
 tv.mirrored=false;gui_tv_dirty(0,719);gui_tv_present();assert(clean==before);
 printf("PASS: %u progress frames across 9 partition/emuMMC phases; actual rectangle drawing, frame publication and maintenance; no task scheduler or physical storage.\n",frame);
}
'''
(d/'frames.c').write_text(c)
subprocess.run([str(w/'toolchains/w64devkit/bin/gcc.exe'),'-std=c11','-O2','-Wall','-Wextra','-Werror','-Wno-unused-parameter',str(d/'frames.c'),'-o',str(d/'frames.exe')],check=True)
r=subprocess.run([str(d/'frames.exe')],check=True,text=True,capture_output=True);print(r.stdout.strip())
# The direct scanout uses existing Hekate addresses, outside the disk/DMA buffers.
maps=(p/'bdk/memory_map.h').read_text()
def address(name):return int(re.search(r'^#define\s+'+name+r'\s+(0x[0-9A-Fa-f]+)',maps,re.M)[1],16)
start=address('NYX_FB2_ADDRESS');end=start+address('NYX_FB_SZ')
assert start%4096==0 and 1280*4%256==0
assert not (start<address('RAM_DISK_ADDR')+address('RAM_DISK_SZ')and address('RAM_DISK_ADDR')<end)
assert start>=address('EMMC_BUF_ALIGNED')+16*1024*1024
assert end<=address('USBD_ADDR')
(w/'nova34_1-tv-frames-check.json').write_text(json.dumps({'passed':True,'result':r.stdout.strip(),'physical_hardware':False,
 'shared_scanout_address':hex(start),'shared_surface_bytes':end-start,'frame_alignment_checked':True,
 'source_sha256':{n:hashlib.sha256((p/n).read_bytes()).hexdigest()for n in ('nyx/nyx_gui/frontend/gui.c','nyx/nyx_gui/frontend/gui_tv.c','nyx/nyx_gui/gfx/gfx.c')}},indent=2))
