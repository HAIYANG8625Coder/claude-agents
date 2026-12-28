#!/usr/bin/env python3
"""Start a video folder: python3 -I <skill>/scripts/new_video.py avatar-video/videos/<date>-<place>-map"""
import json, os, sys
d = sys.argv[1]
if os.path.exists(os.path.join(d, 'place.json')): sys.exit('STOP: %s already has a place.json' % d)
for s in ('assets/logos', 'data', 'renders'): os.makedirs(os.path.join(d, s), exist_ok=True)
w = lambda f, o: json.dump(o, open(os.path.join(d, f), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
name = os.path.basename(os.path.normpath(d))
w('package.json', {'name': name, 'private': True, 'type': 'module'})
w('hyperframes.json', {'$schema': 'https://hyperframes.heygen.com/schema/hyperframes.json', 'authoringSkill': 'hyperframes'})
w('place.json', {'place': '', 'series': '', 'sub': '', 'unit': '家', 'border': {'iso': ''}, 'areas': 'spread', 'asof': '', 'note': '与图中品牌无合作关系',
                 'items': [{'id': '', 'name': '', 'tag': '总部', 'kind': 'company', 'lat': 0, 'lon': 0, 'logo': '', 'source': ''}], 'lines': [{'say': '', 'show': ''}], 'cover': {'title': '', 'foot': ''}})
print('made', d, '- fill in place.json, then run fetch_map.mjs inside it')
