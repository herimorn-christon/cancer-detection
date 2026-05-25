import json

nb = json.load(open(r'c:\Money\diffussion_project\project_new1_organized.ipynb', encoding='utf-8'))

for i, c in enumerate(nb['cells']):
    if c['cell_type'] == 'code':
        src = ''.join(c['source'])
        if 'generate_masks_with_tracking' in src:
            cell_id = c.get('id', '?')
            n = len(c['source'])
            first = c['source'][0].strip()
            print(f"Cell #{i+1}, id={cell_id}, lines={n}, start: {first}")
        if 'POST-SAM CLEANUP' in src:
            cell_id = c.get('id', '?')
            n = len(c['source'])
            first = c['source'][0].strip()
            print(f"Cell #{i+1}, id={cell_id}, lines={n}, start: {first}")
        if 'test_images_dir' in src and 'tmp_images' in src:
            cell_id = c.get('id', '?')
            n = len(c['source'])
            first = c['source'][0].strip()
            print(f"Cell #{i+1}, id={cell_id}, lines={n}, start: {first}")
