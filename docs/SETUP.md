# SETUP — run the pipeline on a new machine (Windows)

Tested on Windows 11 with an AMD GPU (Eevee works fine; no CUDA needed).

## 1. Install
| Tool | Version used | How |
|---|---|---|
| Git | any | `winget install Git.Git` |
| Python | 3.14 (3.11+ should work) | python.org or `winget install Python.Python.3.14` |
| Blender | **5.2.x LTS** (the engine uses the Blender 5 API) | blender.org; default path `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` |
| ffmpeg | 9.x full build | `winget install Gyan.FFmpeg` |

Python packages:
```powershell
python -m pip install -r requirements.txt
```

**Microsoft Store Python:** it installs packages in a per-user folder that `python -I` ignores (`No module named 'numpy'`). Use a project environment instead; `.venv` is not ignored by `.gitignore`, so exclude it locally:
```powershell
python -m venv .venv
Add-Content .git\info\exclude ".venv/"
.venv\Scripts\python.exe -m pip install -r requirements.txt
```
Then run the pipeline with `..\.venv\Scripts\python.exe -I producir.py ...` from `pipeline\`.

Blender 5.3.0 also passes `--chequeo` (collaborator's PC, 2026-11-27). Do not push `.blend` files saved in a newer Blender than the other person has.

## 2. Tell the pipeline where Blender and ffmpeg are (only if not at the default paths)
```powershell
setx BLENDER_EXE "C:\path\to\blender.exe"
setx FFMPEG_EXE  "C:\path\to\ffmpeg.exe"
```
Open a new terminal afterwards. ffmpeg is also found automatically if it is on the PATH or was installed with winget.

## 3. Download the voice models (not in git: 60–115 MB each)
Put them in `pipeline\voz\modelos\`. Each voice needs both files: `.onnx` and `.onnx.json`.

They come from Hugging Face `rhasspy/piper-voices`:
- `es_MX-claude-high` (Spanish narrator) → `es/es_MX/claude/high/`
- `es_MX-ald-medium` → `es/es_MX/ald/medium/`
- `en_US-ryan-high` (English narrator) → `en/en_US/ryan/high/`

Example:
```powershell
mkdir pipeline\voz\modelos
cd pipeline\voz\modelos
foreach ($v in @(@('es/es_MX/claude/high','es_MX-claude-high'), @('es/es_MX/ald/medium','es_MX-ald-medium'), @('en/en_US/ryan/high','en_US-ryan-high'))) {
  foreach ($ext in '.onnx','.onnx.json') {
    curl.exe -L -o "$($v[1])$ext" "https://huggingface.co/rhasspy/piper-voices/resolve/main/$($v[0])/$($v[1])$ext"
  }
}
```

## 4. Smoke test
```powershell
cd pipeline
python -I validar_guion.py guiones\historia-alkemade.json
python -I producir.py guiones\historia-alkemade.json --chequeo
```
`--chequeo` builds the whole Blender scene and runs the QA without rendering (~3–5 min). If it ends with `== control: …`, the setup works. Outputs go to `pipeline\salida\` (ignored by git).

## 5. Rebuild generated files if needed
- `blender\PROPS.blend` is versioned, but it can be rebuilt with `blender --background --factory-startup --python blender\scripts\construir_props.py`. Use absolute paths if it complains.
- Topic caches and transcripts (`pipeline\temas\cache`, `subs`) regenerate with `buscar_temas.py`.

## Notes
- Some old test scripts in `blender/scripts` still have the owner's `D:\CanalNoticias` paths hard-coded in their docstrings or output folders. They are tools, not part of `producir.py`. Adjust them if you use them.
- Renders are heavy: a full draft is ~3,000 frames. The pipeline runs up to 3 Blender processes depending on free RAM (`PARALELO` env var to force).
