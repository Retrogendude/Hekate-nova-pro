"""Complete SD bundles and corresponding source, retaining 34.0.1 fixes."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json
w=Path(__file__).resolve().parent;p=w/'hekate-nova-pro-v34.1';o=w.parent/'outputs';sha=lambda b:hashlib.sha256(b).hexdigest()
reports=['home-check','tv-frames-check','tv-driver-check','tv-lifecycle-check','tv-integration','header-check','copy-check','partition-check','fatfs-check']
for key in reports:
 r=json.loads((w/('nova34_1-'+key+'.json')).read_text());assert r.get('passed')or r.get('result','').startswith('PASS:')
 hashes=r.get('source_sha256',{})
 if isinstance(hashes,dict):
  for n,h in hashes.items():assert sha((p/n).read_bytes())==h,n
note="""HEKATE NOVA PRO v34.1 — quatre nouvelles dispositions d'accueil

Six choix au total dans Réglages Nyx > Apparence > Disposition :
- Tuiles : disposition Nova actuelle, avec une grande tuile Démarrer.
- Carrousel : disposition existante.
- 5 tuiles verticales : cinq colonnes côte à côte, de même largeur et hauteur, sans défilement.
- Mosaïque : deux rangées de trois tuiles. L'assistant d'installation est la sixième tuile, sans bouton doublonné.
- Panorama : large tuile Démarrer horizontale, puis quatre tuiles identiques en dessous.
- Dock console : cinq raccourcis visibles sous une grande présentation de la fonction sélectionnée. Choisir une icône, puis Ouvrir. L'assistant reste accessible en haut.

Choisir la disposition puis Enregistrer et recharger. Fermer sans sauvegarder conserve le choix précédent. Les anciennes valeurs Tuiles / Carrousel restent compatibles. Les nouvelles valeurs sont ajoutées ; la disposition enregistrée n'est pas forcée par l'installation.

Les fonctions, le thème Nova, les fonds d'écran, les PNG personnalisés, les transparences, les couleurs et les contours de sélection sont conservés. Aucun nouveau défilement vertical ou service d'animation n'est ajouté. Le fond Launcher et sa petite icône restent distincts. Les huit langues sont prises en charge ; la police chinoise obligatoire est mise à jour pour les nouveaux caractères.

Les correctifs TV de v34.0 et v34.0.1 sont inclus : image partagée pour les opérations longues, détection USB-C au démarrage déjà docké et reprises espacées. Le code Bluetooth, les opérations de stockage et les protections sont conservés.

Installation : copier le pack complet ou utiliser l'installateur Windows, puis employer le payload v34.1 fourni. Configurations, appairages et personnalisations existants sont conservés. Standard pour une console normale ; 8GB expérimental uniquement pour une console physiquement modifiée en RAM. Aucun formatage nécessaire.

Vérifications : compilation ARM et en-têtes ; 168 cas LVGL réels (six dispositions, huit langues, tailles 20/30/36 et sélecteur), clics, limites des tuiles, absence de chevauchement et choix en attente. 909 images de progression du chemin d'affichage TV vérifiées. Contrôles du service TV et du stockage hérités de v34.0.1 sur sources identiques vérifiées par empreinte. Aucun accès à une carte SD physique ni essai HDMI sur console effectué ici. Le rendu et l'utilisation sur console restent à confirmer.
"""
translations={
'fr':"Quatre nouvelles dispositions : 5 tuiles verticales de même largeur, Mosaïque 3 × 2 avec l'assistant, Panorama et Dock console avec aperçu puis Ouvrir. Les dispositions Tuiles et Carrousel restent disponibles, soit six choix dans Apparence > Disposition. Sans défilement vertical supplémentaire. Thème Nova, PNG, fond Launcher, transparence et sélection conservés. Nouveaux textes dans les huit langues et police chinoise mise à jour. 168 cas d'interface contrôlés sur PC ; essai sur console à effectuer. Correctifs TV de v34.0.1 inclus.",
'en':"Four new home layouts: five equal-width vertical tiles, 3 × 2 Mosaic including the installation assistant, Panorama and Console dock with preview and Open. Existing Tiles and Carousel remain available: six choices under Appearance > Layout. No additional vertical scrolling. Preserve Nova styling, PNG icons, Launcher artwork, opacity and selection. New text in all eight languages; updated required Chinese font. 168 PC UI cases checked; console testing pending. Includes v34.0.1 TV fixes.",
'es':"Cuatro nuevos diseños: cinco mosaicos verticales del mismo ancho, Mosaico 3 × 2 con asistente, Panorama y Dock de consola con vista previa y Abrir. Se conservan Mosaicos y Carrusel: seis opciones en Apariencia > Diseño. Sin desplazamiento vertical adicional. Se mantienen el tema Nova, PNG, fondo Launcher, transparencia y selección. Textos en ocho idiomas y fuente china actualizada. 168 casos de interfaz verificados en PC; falta probar en consola. Incluye las correcciones TV de v34.0.1.",
'it':"Quattro nuove disposizioni: cinque riquadri verticali della stessa larghezza, Mosaico 3 × 2 con assistente, Panorama e Dock console con anteprima e Apri. Riquadri e Carosello restano disponibili: sei scelte in Aspetto > Disposizione. Nessuno scorrimento verticale aggiuntivo. Tema Nova, PNG, sfondo Launcher, trasparenza e selezione mantenuti. Testi in otto lingue e carattere cinese aggiornato. 168 casi UI verificati su PC; prova su console necessaria. Correzioni TV v34.0.1 incluse.",
'de':"Vier neue Startlayouts: fünf gleich breite senkrechte Kacheln, 3 × 2 Mosaik mit Einrichtungsassistent, Panorama und Konsolen-Dock mit Vorschau und Öffnen. Kacheln und Karussell bleiben verfügbar: sechs Optionen unter Erscheinungsbild > Layout. Kein zusätzliches vertikales Scrollen. Nova-Stil, PNG-Symbole, Launcher-Bild, Transparenz und Auswahl bleiben erhalten. Texte in acht Sprachen und aktualisierte chinesische Schrift. 168 UI-Fälle am PC geprüft; Konsolentest ausstehend. TV-Korrekturen aus v34.0.1 enthalten.",
'pt':"Quatro novas disposições: cinco blocos verticais da mesma largura, Mosaico 3 × 2 com assistente, Panorama e Dock da consola com pré-visualização e Abrir. Blocos e Carrossel continuam disponíveis: seis opções em Aparência > Disposição. Sem deslocamento vertical adicional. Tema Nova, PNG, fundo Launcher, transparência e seleção mantidos. Textos em oito idiomas e fonte chinesa atualizada. 168 casos de interface verificados no PC; falta testar na consola. Inclui correções TV da v34.0.1.",
'ru':"Четыре новых варианта главного экрана: пять вертикальных плиток одинаковой ширины, Мозаика 3 × 2 с мастером установки, Панорама и Панель консоли с предпросмотром и кнопкой открытия. Плитки и Карусель сохранены: всего шесть вариантов в настройках оформления. Без дополнительной вертикальной прокрутки. Стиль Nova, PNG, фон Launcher, прозрачность и выделение сохранены. Тексты на восьми языках, китайский шрифт обновлён. На ПК проверено 168 сценариев интерфейса; нужен тест на консоли. Включены исправления TV из v34.0.1.",
'zh-CN':"新增四种主屏幕布局：五列等宽竖向磁贴、包含安装向导的 3 × 2 网格、全景、带预览和打开按钮的主机栏。保留磁贴与轮播，共六种布局，可在外观设置中选择。无需额外纵向滚动。保留 Nova 主题、PNG 图标、Launcher 背景、透明度与选中效果。新文本支持八种语言，并更新必需的中文字体。已在 PC 验证 168 个界面场景，仍需主机实测。包含 v34.0.1 的 TV 修复。"
}
(o/'LIRE-MOI-NOVA34.1.txt').write_text(note,encoding='utf-8');(p/'LIRE-MOI-V34.1.txt').write_text(note,encoding='utf-8')
summary={}
for suffix in ('','-8GB'):
 with ZipFile(o/('hekate-nova-pro-v34.0.1'+suffix+'.zip'))as z:
  files={n:z.read(n)for n in z.namelist()if not n.endswith('/')and not n.startswith(('hekate_nova_pro_','bootloader/payloads/hekate_nova_pro_','verification/'))}
 for name in ('nyx.bin','libsys_lp0.bso','libsys_minerva.bso'):files['bootloader/sys/'+name]=(p/'output'/name).read_bytes()
 files['bootloader/sys/Nova-Chinese-Simplified.nyxf']=(p/'nyx/nyx_gui/fonts/sd/Nova-Chinese-Simplified.nyxf').read_bytes()
 payload=bytearray((p/'output/hekate.bin').read_bytes());assert not payload[0x122]&1
 if suffix:payload[0x122]|=1
 name='hekate_nova_pro_6.5.5_v34_1'+('_8GB_EXPERIMENTAL'if suffix else'')+'.bin'
 files[name]=files['bootloader/update.bin']=files['bootloader/payloads/'+name]=bytes(payload)
 files['LIRE-MOI.txt']=files['documentation/ACCUEIL-V34.1.txt']=note.encode()
 for code,text in translations.items():files['documentation/changelogs/CHANGELOG-NOVA34.1-'+code+'.md']=('# Hekate Nova Pro v34.1\n\n'+text+'\n').encode()
 for key in reports:
  name='nova34_1-'+key+'.json';files['verification/'+name]=(w/name).read_bytes()
 files['BUILD-INFO.json']=json.dumps({'version':'34.1','variant':'8GB-experimental'if suffix else'standard','compiled':True,'home_layouts':6,'real_lvgl_cases':168,'physical_console_test':False,'tv_fixes_from':'34.0.1'},indent=2).encode()
 del files['BUNDLE-MANIFEST.json'];files['BUNDLE-MANIFEST.json']=json.dumps({n:sha(b)for n,b in sorted(files.items())},indent=2).encode()
 target=o/('hekate-nova-pro-v34.1'+suffix+'.zip');assert not target.exists()
 with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=6)as z:
  for n,b in sorted(files.items()):z.writestr(n,b)
 with ZipFile(target)as z:
  assert z.testzip()is None
  for n,h in json.loads(z.read('BUNDLE-MANIFEST.json')).items():assert sha(z.read(n))==h,n
 summary[target.name]={'bytes':target.stat().st_size,'sha256':sha(target.read_bytes()),'files':len(files)}
with ZipFile(o/'hekate-nova-pro-v34.0.1-sources.zip')as z:
 files={n:z.read(n)for n in z.namelist()if not n.endswith('/')and not n.startswith(('hekate-nova-pro-v34.0.1/','build-tools/','verification/'))}
for f in p.rglob('*'):
 if f.is_file()and not any(x in ('build','output','.git','__pycache__')for x in f.relative_to(p).parts)and f.name not in ('payload_00.h','payload_01.h'):files['hekate-nova-pro-v34.1/'+f.relative_to(p).as_posix()]=f.read_bytes()
for f in w.glob('*nova34_1*.py'):files['build-tools/'+f.name]=f.read_bytes()
for f in (w/'nova34_1-tv-tests').rglob('*'):
 if f.is_file()and f.suffix!='.exe':files['build-tools/nova34_1-tv-tests/'+f.relative_to(w/'nova34_1-tv-tests').as_posix()]=f.read_bytes()
for key in reports:
 name='nova34_1-'+key+'.json';files['verification/'+name]=(w/name).read_bytes()
target=o/'hekate-nova-pro-v34.1-sources.zip';assert not target.exists()
with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=6)as z:
 for n,b in sorted(files.items()):z.writestr(n,b)
summary[target.name]={'bytes':target.stat().st_size,'sha256':sha(target.read_bytes()),'files':len(files)}
(w/'nova34_1-package-check.json').write_text(json.dumps({'passed':True,'archives':summary,'hardware_validated':False},indent=2))
(o/'hekate-nova-pro-v34.1-SHA256.txt').write_text(''.join(v['sha256']+'  '+n+'\n'for n,v in summary.items()))
print(json.dumps(summary,indent=2))
