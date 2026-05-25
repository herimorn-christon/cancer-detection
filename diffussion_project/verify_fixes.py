import json, re, sys

with open('project_new1_organized.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cells = nb['cells']
all_sources = []
for i, c in enumerate(cells):
    src = ''.join(c.get('source', []))
    all_sources.append((i, src))

full_text = '\n'.join(s for _, s in all_sources)
results = []

def log(msg):
    results.append(msg)

log('=== FIX 1: Valid JSON ===')
log(f'PASS: File is valid JSON with {len(cells)} cells')

log('')
log('=== FIX 2: Section 8 print string properly terminated ===')
found2 = False
for i, src in all_sources:
    if 'Diffusion function ready' in src:
        raw_lines = cells[i]['source']
        for li, line in enumerate(raw_lines):
            if 'Diffusion function ready' in line:
                log(f'  Cell {i}, line {li}: {repr(line)}')
                found2 = True
                if '\\"' in line and line.rstrip().endswith('\\"'):
                    log('  FAIL: Ends with backslash-escaped quote issue')
                else:
                    log('  PASS: String properly terminated')
if not found2:
    log('  FAIL: String not found at all')

log('')
log('=== FIX 3: Section 7 cell that CALLS build_labeled_dataset() ===')
found_call = False
for i, src in all_sources:
    lines = src.split('\n')
    for line in lines:
        stripped = line.strip()
        if 'build_labeled_dataset(' in stripped and not stripped.startswith('def '):
            log(f'  Cell {i}: {stripped[:100]}')
            found_call = True
if found_call:
    log('  PASS: Found call to build_labeled_dataset()')
else:
    log('  FAIL: No call to build_labeled_dataset() found')

log('')
log('=== FIX 4: metadata filename is metadata.jsonl ===')
for i, src in all_sources:
    if 'metadata.jsonl' in src:
        lines = src.split('\n')
        for line in lines:
            if 'metadata.jsonl' in line:
                log(f'  Cell {i}: {line.strip()[:100]}')
if 'warehouse_items_metadata.jsonl' in full_text:
    log('  FAIL: Found warehouse_items_metadata.jsonl')
else:
    log('  PASS: No warehouse_items_metadata.jsonl found')

log('')
log('=== FIX 5: clip install uses git+https://github.com/openai/CLIP.git ===')
for i, src in all_sources:
    lines = src.split('\n')
    for line in lines:
        if 'pip install' in line and ('clip' in line.lower() or 'CLIP' in line):
            log(f'  Cell {i}: {line.strip()[:120]}')
if 'git+https://github.com/openai/CLIP.git' in full_text:
    log('  PASS: Correct CLIP install URL found')
else:
    log('  FAIL: Correct CLIP install URL not found')

log('')
log('=== FIX 6: torchvision (not torch-vision) ===')
if 'torch-vision' in full_text:
    log('  FAIL: Found torch-vision')
else:
    log('  PASS: No torch-vision found')
if 'torchvision' in full_text:
    log('  PASS: torchvision found')

log('')
log('=== FIX 7: Local path fallback uses os.path.join(os.getcwd(), AutoLabelingResearch) ===')
found7 = False
for i, src in all_sources:
    if 'AutoLabelingResearch' in src and 'os.getcwd()' in src:
        lines = src.split('\n')
        for line in lines:
            if 'AutoLabelingResearch' in line and 'os.getcwd()' in line:
                log(f'  Cell {i}: {line.strip()[:120]}')
                found7 = True
if found7:
    log('  PASS')
else:
    for i, src in all_sources:
        if 'AutoLabelingResearch' in src:
            lines = src.split('\n')
            for line in lines:
                if 'AutoLabelingResearch' in line:
                    log(f'  Cell {i}: {line.strip()[:120]}')
    log('  NEEDS REVIEW: os.getcwd() + AutoLabelingResearch pattern not found')

log('')
log('=== FIX 8: torch.load() has weights_only=False ===')
torch_load_lines = []
for i, src in all_sources:
    lines = src.split('\n')
    for line in lines:
        if 'torch.load(' in line:
            torch_load_lines.append((i, line.strip()))
            log(f'  Cell {i}: {line.strip()[:120]}')
all_have_weights = all('weights_only=False' in l for _, l in torch_load_lines)
if torch_load_lines and all_have_weights:
    log('  PASS: All torch.load() calls have weights_only=False')
elif not torch_load_lines:
    log('  INFO: No torch.load() calls found')
else:
    for i, l in torch_load_lines:
        if 'weights_only=False' not in l:
            log(f'  FAIL: Cell {i} missing weights_only=False: {l[:100]}')

log('')
log('=== FIX 9: No bare except: clauses ===')
bare_except = []
for i, src in all_sources:
    lines = src.split('\n')
    for li, line in enumerate(lines):
        stripped = line.strip()
        if stripped == 'except:':
            bare_except.append((i, li, line))
            log(f'  Cell {i}, line {li}: {line.strip()}')
if bare_except:
    log('  FAIL: Found bare except: clauses')
else:
    log('  PASS: No bare except: clauses found')

except_exception = []
for i, src in all_sources:
    if 'except Exception' in src:
        except_exception.append(i)
log(f'  INFO: Found except Exception in cells: {except_exception}')

log('')
log('=== FIX 10: confidence_scores has empty-list guard ===')
found10 = False
for i, src in all_sources:
    if 'confidence_scores' in src:
        lines = src.split('\n')
        for line in lines:
            if 'confidence_scores' in line and ('if ' in line or 'len(' in line):
                log(f'  Cell {i}: {line.strip()[:120]}')
                found10 = True
if found10:
    log('  PASS: Guard found')
else:
    log('  NEEDS REVIEW: Could not confirm empty-list guard pattern')
    for i, src in all_sources:
        if 'confidence_scores' in src:
            lines = src.split('\n')
            for line in lines:
                if 'confidence_scores' in line:
                    log(f'  Cell {i}: {line.strip()[:100]}')

log('')
log("=== FIX 11: CHECKPOINT_PATH uses CONFIG['checkpoints_dir'] ===")
for i, src in all_sources:
    if 'CHECKPOINT_PATH' in src:
        lines = src.split('\n')
        for line in lines:
            if 'CHECKPOINT_PATH' in line:
                log(f'  Cell {i}: {line.strip()[:120]}')
if "CONFIG['checkpoints_dir']" in full_text or 'CONFIG["checkpoints_dir"]' in full_text:
    log("  PASS: CONFIG['checkpoints_dir'] found")
else:
    log("  FAIL: CONFIG['checkpoints_dir'] not found")

log('')
log('=== FIX 12: No unused import uuid ===')
uuid_imports = []
uuid_uses = []
for i, src in all_sources:
    if 'import uuid' in src:
        uuid_imports.append(i)
        log(f'  Cell {i}: import uuid found')
    if 'uuid.' in src or 'uuid4' in src or 'uuid1' in src:
        uuid_uses.append(i)
if uuid_imports and not uuid_uses:
    log('  FAIL: import uuid found but never used')
elif uuid_imports:
    log(f'  INFO: uuid imported in cells {uuid_imports}, used in cells {uuid_uses}')
else:
    log('  PASS: No import uuid found')

output = '\n'.join(results)
with open('verify_results.txt', 'w', encoding='utf-8') as f:
    f.write(output)
sys.stdout.buffer.write(output.encode('utf-8'))
