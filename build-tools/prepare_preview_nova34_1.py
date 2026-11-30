from pathlib import Path
from zipfile import ZipFile
import re,shutil
w=Path(__file__).resolve().parent;p=w/'hekate-nova-pro-v34.1';s=(w/'render_lvgl_preview_nova34a4.py').read_text().replace('34-alpha4','34.1').replace('34a4','34_1')
macros='\n'.join(line for line in (p/'nyx/nyx_gui/config.h').read_text().splitlines()if line.startswith('#define HOME_LAYOUT'))
s=s.replace('#define HOME_LAYOUT_TILES 0\n#define HOME_LAYOUT_CAROUSEL 1',macros)
s=s.replace('n_cfg.home_layout=!strcmp(argv[3],"carousel");','n_cfg.home_layout=getenv("NYX_HOME_LAYOUT")?atoi(getenv("NYX_HOME_LAYOUT")):!strcmp(argv[3],"carousel");')
# Existing home checks assume a large launch card. Retain them for both old
# layouts; exercise each new layout with separate geometry/action checks.
s=s.replace('if(!strcmp(argv[3],"home")||!strcmp(argv[3],"carousel")){\n lv_obj_t *card=', 'if((!strcmp(argv[3],"home")||!strcmp(argv[3],"carousel"))&&n_cfg.home_layout<HOME_LAYOUT_COLUMNS){\n lv_obj_t *card=')
s=s.replace('int main(int argc,char**argv){','int main(int argc,char**argv){')
(w/'render_lvgl_preview_nova34_1.py').write_text(s)
root=w/'test-sd-nova34_1';fonts=root/'nyx/nyx_gui/fonts/sd';fonts.mkdir(parents=True,exist_ok=True)
for f in (p/'nyx/nyx_gui/fonts/sd').iterdir():
 if f.is_file():shutil.copy2(f,fonts/f.name)
with ZipFile(w.parent/'outputs/hekate-nova-pro-v34.0.1.zip')as z:
 for n in z.namelist():
  if n.startswith(('wallpapers/','icone/'))and not n.endswith('/'):
   f=root/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
print('Prepared actual LVGL renderer and SD assets.')
