from pathlib import Path
import json,re
w=Path(__file__).resolve().parent;p=w/'hekate-nova-pro-v34.1/nyx/nyx_gui'
rows=[
['Five columns','5 tuiles verticales','5 mosaicos verticales','5 riquadri verticali','5 вертикальных плиток','5 senkrechte Kacheln','5 blocos verticais','五列磁贴'],
['Mosaic','Mosaïque','Mosaico','Mosaico','Мозаика','Mosaik','Mosaico','网格'],
['Panorama','Panorama','Panorama','Panorama','Панорама','Panorama','Panorama','全景'],
['Console dock','Dock console','Dock de consola','Dock console','Панель консоли','Konsolen-Dock','Dock da consola','主机栏'],
['Set up SD partitions and emuMMC step by step.','Préparer les partitions SD et l’emuMMC étape par étape.','Prepara las particiones SD y emuMMC paso a paso.','Prepara le partizioni SD ed emuMMC passo dopo passo.','Пошаговая настройка разделов SD и emuMMC.','SD-Partitionen und emuMMC Schritt für Schritt einrichten.','Prepare as partições SD e a emuMMC passo a passo.','逐步设置 SD 分区和 emuMMC。']]
c=json.loads((p/'localization_catalog.json').read_text(encoding='utf-8'))
for row in rows:assert len(row)==8;c[row[0]]=row
(p/'localization_catalog.json').write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
q=lambda s:json.dumps(s,ensure_ascii=False);keys=sorted(c);lines=['/* Nova v34.1: en fr es it ru de pt zh-CN. */','static const locale_entry locale_catalog[] = {']
for k in keys:lines.append('    {'+q(k)+', {'+', '.join(map(q,c[k]))+'}},')
lines.append('};');r=[i for i,k in enumerate(keys)if '%' in k and len(re.findall('[A-Za-z]',k))>=5]
lines.append('static const uint16_t locale_pattern_rows[] = {'+', '.join(map(str,r))+'};')
first=[keys[i].encode()[0]for i in r];lines.append('static const uint16_t locale_pattern_start[257] = {'+', '.join(str(sum(ch<code for ch in first))for code in range(257))+'};')
(p/'localization_catalog.inc').write_text('\n'.join(lines)+'\n',encoding='utf-8')
characters=sorted({ord(ch)for v in c.values()for ch in v[7]if ord(ch)>=32});(w/'nova34_1-zh-characters.json').write_text(json.dumps(characters))
f=w/'build_nova34_1_chinese_font.py';f.write_text((w/'build_nova34a4_chinese_font.py').read_text().replace('34-alpha4','34.1').replace('34a4','34_1'))
print('Five new phrases translated in all 8 locales; pattern indices regenerated.')
