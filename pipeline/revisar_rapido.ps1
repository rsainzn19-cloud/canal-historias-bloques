# Revisión rápida de una historia: un frame por línea + avisos de cámara, sin render completo.
# Uso: powershell -File revisar_rapido.ps1 <id>
param([string]$id)
$P = $PSScriptRoot; $py = (Get-Command python).Source   # (obsoleto: hoy se usa producir.py --revision)
$b = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" }
$fr = & $py -I -c "import json;tm=json.load(open(r'$P\voz\$id\tiempos.json',encoding='utf-8'));print(','.join(str(int((t['t0']*.35+t['t1']*.65)*30)+1) for t in tm['lineas']))"
$env:SOLO_FRAMES = $fr
$out = "$P\salida\$id\chk_rapido"
& $b --background --factory-startup --python "$P\animar_historia.py" -- "$P\guiones\$id.json" "$P\voz\$id\tiempos.json" $out prueba 2>&1 | Select-String -Pattern 'AVISO|HISTORIA_OK|Error|Traceback|line \d+' | ForEach-Object { $_.Line }
$env:SOLO_FRAMES = ''
& $py -I -c "
from PIL import Image, ImageDraw, ImageFont
import glob,os
fs=sorted(glob.glob(r'$out\chk_*.png')); f=ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf',14)
ims=[Image.open(x).convert('RGB').resize((216,384)) for x in fs]; cols=6
sh=Image.new('RGB',(216*cols,402*((len(ims)+cols-1)//cols)),'#0d111d'); d=ImageDraw.Draw(sh)
for i,(p,im) in enumerate(zip(fs,ims)): x,y=(i%cols)*216,(i//cols)*402; sh.paste(im,(x,y)); d.text((x+4,y+386),os.path.basename(p),fill='white',font=f)
sh.save(r'$P\salida\$id\chk_rapido.jpg',quality=88); print('hoja lista')
"
