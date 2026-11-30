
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
void gfx_set_rect_pitch(u32 *fb, const u32 *buf, u32 stride, u32 pos_x, u32 pos_y, u32 pos_x2, u32 pos_y2)
{
	u32 *ptr = (u32 *)buf;
	u32 line_size = pos_x2 - pos_x + 1;
	//ptr = gfx_debug_rect(buf, pos_x, pos_y, pos_x2, pos_y2);
	for (u32 y = pos_y; y <= pos_y2; y++)
	{
		memcpy(&fb[pos_x + y * stride], ptr, line_size * sizeof(u32));
		ptr += line_size;
	}
}
void gui_tv_dirty(int y1, int y2)
{
    if (!tv.mirrored)
        return;
    if (y1 < 0) y1 = 0;
    if (y2 >= 720) y2 = 719;
    if (y1 < tv.dirty_first) tv.dirty_first = y1;
    if (y2 > tv.dirty_last) tv.dirty_last = y2;
}
void gui_tv_present(void)
{
    if(!tv.mirrored||!tv.fb)return;
    if (tv.dirty_last >= tv.dirty_first) {
        bpmp_mmu_maintenance(BPMP_MMU_MAINT_CLEAN_WAY, false);
        tv.dirty_first = 720;
        tv.dirty_last = -1;
    }
}
static void _disp_fb_flush(int32_t x1, int32_t y1, int32_t x2, int32_t y2, const lv_color_t *color_p)
{
	/* A refresh can contain many small rectangles. Wait once before updating
	 * the source buffer, then present their completed frame together. */
	if (!display_frame_dirty && disp_init_done)
		vic_wait_idle_poll(gui_bluetooth_draw_poll);

	// Draw to intermediate non-rotated framebuffer.
	for (int y = y1; y <= y2; y += 16)
	{
		int bottom = y + 15 > y2 ? y2 : y + 15;
		gfx_set_rect_pitch((u32 *)NYX_FB2_ADDRESS, (const u32 *)color_p + (y - y1) * (x2 - x1 + 1), 1280, x1, y, x2, bottom);
		gui_bluetooth_draw_poll();
	}
	gui_tv_dirty(y1, y2);
	gui_bluetooth_poll_fast();
	display_frame_dirty = true;
	if ((x2 - x1 + 1) > 600)
		display_frame_ready = true;

	lv_flush_ready();
}
static void _disp_fb_present(uint32_t elapsed, uint32_t pixels)
{
	(void)elapsed;
	(void)pixels;
	if (!display_frame_dirty)
		return;

	/* LVGL calls this once after all dirty rectangles have been flushed.
	 * Rotating the full frame per rectangle stalls input and scrolling. */
	// Publish the shared source before either display engine consumes it.
	gui_tv_present();
	if (disp_init_done)
		vic_compose_poll(gui_bluetooth_draw_poll);
	else if (display_frame_ready)
	{
		disp_init_done = true;
		_nyx_disp_init();
	}
	display_frame_dirty = false;
	display_frame_ready = false;
}
static void lv_refr_now(void){
 u32 color=(phase<<16)|percent;
 for(u32 i=0;i<600*32;i++)patch[i]=color;
 _disp_fb_flush(100,300,699,331,patch); // bar split across 16-line chunks
 _disp_fb_flush(720,300,799,331,patch); // percentage
 _disp_fb_flush(100,200,399,215,patch); // phase text
 _disp_fb_present(0,0);frame++;
}
void manual_system_maintenance(bool refresh)
{
	if (diagnostics_suspended)
	{
		if (refresh)
			lv_refr_now();
		return;
	}
	// Long storage/USB operations also service wireless input cooperatively.
	gui_bluetooth_poll_fast();
	for (u32 task_idx = 0; task_idx < (sizeof(system_maintenance_tasks_t) / sizeof(lv_task_t *)); task_idx++)
	{
		lv_task_t *task = system_tasks.tasks[task_idx];
		if (task && (lv_tick_elaps(task->last_run) >= task->period))
		{
			task->last_run = lv_tick_get();
			task->task(task->param);
		}
	}
	if (refresh)
		lv_refr_now();
	gui_tv_service();
}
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
