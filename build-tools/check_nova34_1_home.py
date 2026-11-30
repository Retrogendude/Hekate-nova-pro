"""Run real LVGL UI/touch/choice code with simulated platform I/O."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from PIL import Image,ImageDraw
import subprocess,os,json,hashlib,time
w=Path(__file__).resolve().parent;d=w/'lvgl-preview-nova34_1';p=w/'hekate-nova-pro-v34.1';fonts=w/'test-sd-nova34_1/nyx/nyx_gui/fonts/sd'
out=w.parent/'outputs/preview-nova34.1';out.mkdir(exist_ok=True)
jobs=[('carousel' if layout==1 else 'home',layout,lang,size,0)for layout in range(6)for lang in range(8)for size in (20,30,36)]
jobs += [('appearance',0,lang,size,2)for lang in range(8)for size in (20,30,36)]
def run(job,dump=False):
 scene,layout,lang,size,tab=job;env=os.environ.copy()
 env.update({'NYX_HOME_LAYOUT':str(layout),'NYX_PREVIEW_WALLPAPER':'Nova-Carbon-Cyan.bmp','NYX_PREVIEW_LAUNCH':'Launcher.png'})
 if not dump:env['NYX_PREVIEW_NO_DUMP']='1'
 else:env.pop('NYX_PREVIEW_NO_DUMP',None)
 started=time.monotonic();r=subprocess.run([str(d/'preview.exe'),str(fonts),str(d/'res.pak'),scene,str(lang),str(size),str(tab)],cwd=d,env=env,capture_output=True,text=True,timeout=60)
 return {'job':job,'passed':r.returncode==0,'elapsed_s':round(time.monotonic()-started,2),'output':r.stdout+r.stderr}
results=[]
with ThreadPoolExecutor(max_workers=4)as pool:
 for future in as_completed([pool.submit(run,j)for j in jobs]):
  item=future.result();results.append(item)
  if not item['passed']:print('FAIL',item,flush=True)
  if len(results)%24==0:print(f'Checked {len(results)} / {len(jobs)} screens',flush=True)
failed=[x for x in results if not x['passed']]
report={'passed':not failed,'cases':len(results),'languages':8,'sizes':[20,30,36],'layouts':6,'real_lvgl_and_touch':True,'hardware_validated':False,'results':results}
(w/'nova34_1-home-check.json').write_text(json.dumps(report,indent=2))
assert not failed,f'{len(failed)} failed UI cases'
for layout,name in [(2,'colonnes'),(3,'mosaique'),(4,'panorama'),(5,'dock')]:
 r=run(('home',layout,1,30,0),True);assert r['passed'],r
 Image.open(d/'preview.ppm').save(out/(name+'.png'))
r=run(('appearance',0,1,30,2),True);assert r['passed'],r
Image.open(d/'preview.ppm').save(out/'reglages.png')
canvas=Image.new('RGB',(1280,776),'#10151d');draw=ImageDraw.Draw(canvas)
for i,(name,label)in enumerate([('colonnes','5 tuiles verticales'),('mosaique','Mosaïque'),('panorama','Panorama'),('dock','Dock console')]):
 im=Image.open(out/(name+'.png'));im.thumbnail((624,351));x=8+(i%2)*640;y=30+(i//2)*388
 canvas.paste(im,(x,y));draw.text((x+8,y-21),label,fill='#55c9f1')
canvas.save(out/'apercu-dispositions.png')
report['source_sha256']={n:hashlib.sha256((p/n).read_bytes()).hexdigest()for n in ('nyx/nyx_gui/frontend/gui_nova.c','nyx/nyx_gui/frontend/gui.c','nyx/nyx_gui/frontend/gui_appearance.c','nyx/nyx_gui/config.c','nyx/nyx_gui/nyx.c','nyx/nyx_gui/localization_catalog.inc')}
(w/'nova34_1-home-check.json').write_text(json.dumps(report,indent=2))
print(f'PASS: {len(results)} actual LVGL cases, six layouts, eight locales, 20/30/36px; touch routing and pending choices checked. No console hardware exercised.')
