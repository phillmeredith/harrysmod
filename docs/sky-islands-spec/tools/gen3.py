import json
S = json.load(open('/tmp/spec/out/spec.json'))
o = []; w = o.append
def xyz(p): return ','.join(str(round(v, 1) if isinstance(v, float) else v) for v in p) if isinstance(p, (list, tuple)) else (f"{p['x']},{p['y']},{p['z']}" if isinstance(p, dict) and 'y' in p else str(p))
def bx(b): return f"x {b['x'][0]}..{b['x'][1]}, z {b['z'][0]}..{b['z'][1]}" + (f", floor y {b['y_floor']}" if 'y_floor' in b else '')
W = S['world']
w('# Sky Islands v4: world spec for Silver Stables\n')
w("This is a description of Phill and Harry's Minecraft Bedrock world **Sky Islands v4** (`Sky_Islands_2026-12-14_v4.mcworld`), written so that Silver Stables can rebuild it in three.js at **1 block = 1 metre**. `spec.json` holds the same facts as data, with the long lists in full. The `data/` folder has height maps, material maps, voxel copies of the key builds, and plans.\n")
w('**How it was read.** Values come from the v4 world file and the build scripts, not from memory. I scanned every stored chunk on a 2 m grid and read each exported build box at 1 m, with full block states. Places, signs and routes come from the world properties the add-on reads. Where I had to infer something or am unsure, the text says so.\n')
w('**Axes.** x = east, z = south, y = up, as in Minecraft. A point written `x,y,z` is in absolute world blocks. Three.js is y-up as well, so you can use x → x, y → y, z → z directly; north is −z.\n')
w('![overview](data/overview_map.png)\n')
w('## Contents\n1. The world overall\n2. Named areas\n3. The riding centre (and Horseshoe Creek)\n4. Builds\n5. Floating islands\n6. Water\n7. Trees and plants\n8. Paths, roads and tracks\n9. Gameplay places\n10. Known problems and unfinished work\n11. Assets for a hyperreal rebuild (models, textures, materials)\n12. Data files and formats\n')
# 1
w('## 1. The world overall\n')
f = W['file']; g = W['generator']
w(f"- **Settings:** Creative mode, Normal difficulty, cheats on, coordinates on, no experiments. Last opened with {f['last_opened_with']}. **Spawn {xyz(f['spawn'])}** (radius 0), which is in Harry's yard car park area.")
w(f"- **Generator:** {g['level_dat_generator']} with layers {g['flat_layers']}. {g['meaning']}")
w(f"- **How it was made:** {g['how_built']}")
w('- **Source worlds and offsets:**')
for s in W['source_worlds_and_offsets']:
    w(f"  - {s['name']}: {s.get('transform', 'built new')}. Covers: {s['covers']}.")
b = W['bounds']
w(f"- **Bounds:** the planned canvas is x {b['planet_canvas']['x'][0]}..{b['planet_canvas']['x'][1]}, z {b['planet_canvas']['z'][0]}..{b['planet_canvas']['z'][1]} (11.8 × 9.6 km). Land spans about x {b['land_extent_approx']['x'][0]}..{b['land_extent_approx']['x'][1]}, z {b['land_extent_approx']['z'][0]}..{b['land_extent_approx']['z'][1]}. Only {round(b['stored_fraction_of_scan_grid']*100)}% of the scanned grid holds stored chunks. Everything else is open sea made by the flat generator.")
w(f"- **Sea level:** {W['sea_level']['note']}")
h = W['height_range']
w(f"- **Height range:** y {h['world_min']}..{h['world_max']}. The highest block found is at y {h['highest_block_found']} (sky island peaks reach the build limit). Home Vale floor is {h['Home_Vale_floor']}, the yard floor is y {h['yard_floor']}, and the Old Kingdom ground is {h['Old_Kingdom_ground']}.")
w('- **Still planned or untested:** ' + '; '.join(W['still_planned_or_untested']) + '.\n')
# 2
A = S['areas']
w('## 2. Named areas\n')
w(A['note'] + ' Ground y is given as min / median / max.\n')
w("### What Phill's names refer to\n")
for k, v in A['phill_names_mapping'].items(): w(f"- **{k}:** {v}")
w('\n### Every land\n')
w('| id | name | bbox x0,z0,x1,z1 | area ha | ground y | peak x,y,z | purpose / feel | places on it |')
w('|---|---|---|---|---|---|---|---|')
for l in A['lands']:
    w(f"| {l['id']} | {l['name']} | {','.join(map(str, l['bbox_xz']))} | {l['area_ha']} | {'/'.join(map(str, l['ground_y_min_median_max']))} | {xyz(l['peak_xyz'])} | {l['purpose_feel']} | {', '.join(l['places'][:10])}{' …' if len(l['places']) > 10 else ''} |")
st = A['stormfall']
w('\n### Stormfall: 8 regions and the Stormcrown\n')
w("Stormfall is the family survival island. You arrive at the Castaway Camp with nothing. Each region has a shard and a beacon, and calming a region stops its monsters. The finale is at the Stormcrown citadel: place the 4 shards, survive raider waves, then fight the Stormbeast. A storm bell resets everything. " + st['note'] + '\n')
w('| region | name | planned centre | bbox x0,z0,x1,z1 | area ha |'); w('|---|---|---|---|---|')
for k, v in st['regions'].items(): w(f"| {k} | {st['region_names'][k]} | {xyz(v['planned_centre'])} | {','.join(map(str, v['bbox']))} | {v['area_ha']} |")
c = st['stormcrown']
w(f"\n**Stormcrown:** a sea stack centred at {xyz(c['stack_centre'])}. The altar is at {xyz(c['altar'])} and the arena at {xyz(c['arena']['centre'])} (radius {c['arena']['radius']}, floor y {c['arena']['floor_y']}). The causeway runs from {xyz(c['causeway']['start'])} to {xyz(c['causeway']['end'])}, and the storm stair climbs from {xyz(c['storm_stair']['bottom'])} to {xyz(c['storm_stair']['top'])}. The citadel box is {xyz(c['build_bbox'][:3])} → {xyz(c['build_bbox'][3:])}. Anchor details for every shard, beacon, camp, sign and road are in `spec.json` under gameplay.stormfall.\n")
# 3
R = S['riding_centre']
w("## 3. The riding centre\n")
w(f"Harry's yard is a copy of the real **Washington Riding Centre** (Washington, Tyne and Wear, UK). The add-on generates it from `yard.ts`. **Origin {xyz(R['origin'])}**: every relative coordinate is added to this. The site is 128 × 120 blocks with a 24-block margin, covering {R['bounds_abs']['x'][0]}..{R['bounds_abs']['x'][1]} × {R['bounds_abs']['z'][0]}..{R['bounds_abs']['z'][1]}. The floor is y {R['floor_y']}. Spawn is {xyz(R['spawn'])}, and Harry arrives in the car park at {xyz(R['arrive_car_park'])}.\n")
w(R['note'] + '\n')
w('![riding centre plan](data/plans/hv_riding_centre_top.png)\n')
w('| building | where (absolute) | details |'); w('|---|---|---|')
for b in R['buildings']:
    where = bx(b['abs']) if 'abs' in b and 'x' in b['abs'] and 'z' in b['abs'] else (f"centre {xyz(b['abs']['centre'])}, radii {b['abs']['radii_xz']}" if 'abs' in b and 'centre' in b['abs'] else (f"x {b['abs']['x'][0]}..{b['abs']['x'][1]}, boxes start z {b['abs']['z_box_starts']}" if 'abs' in b and 'z_box_starts' in b['abs'] else (f"z {b['abs']['z']}" if 'abs' in b else xyz(b.get('at', '')))))
    det = []
    if 'rel' in b: det.append('rel ' + b['rel'])
    if 'white_car' in b: det.append(f"white car {xyz(b['white_car'])}, horsebox {xyz(b['horsebox'])}")
    if 'hut' in b: det.append('hut ' + bx(b['hut']))
    if 'den' in b: det.append("Harry's Den " + bx(b['den']))
    if 'gate' in b: det.append(f"gate x {b['gate']['x']}, z {b['gate']['z'][0]}..{b['gate']['z'][1]}")
    if 'faces' in b: det.append('faces ' + b['faces'])
    if 'note' in b: det.append(b['note'])
    if 'eave_height' in b: det.append(f"eaves {b['eave_height']} high")
    w(f"| {b['name']} | {where} | {'; '.join(det)} |")
p = R['buildings'][6]['parts']
w(f"\n**Main building detail.** The indoor school is {bx(p['indoor_school'])}. The front doors are on the west wall (x {p['front_doors']['x']}, z {p['front_doors']['z'][0]}..{p['front_doors']['z'][1]}). The green fire doors are on the east wall (x {p['green_fire_doors']['x']}, z {p['green_fire_doors']['z'][0]}..{p['green_fire_doors']['z'][1]}), next to a roller door at z {p['roller_door']['z'][0]}..{p['roller_door']['z'][1]}. Reception, café and viewing room are at {bx(p['reception_cafe_viewing'])}, with stairs at {bx(p['stairs'])} up to a first floor at y {p['upstairs_floor_y']}. The shop counter is at {xyz(p['shop'])} and the starter chest at {xyz(p['starter_chest'])}.")
s = p['indoor_stables']
w(f"\n**Indoor stables.** There are two rows of 8 boxes, each 5 wide, starting at x {s['boxes_x']}. The north row covers z {s['north_row_z'][0]}..{s['north_row_z'][1]} with box fronts at z {s['north_fronts_z']}. The south row covers z {s['south_row_z'][0]}..{s['south_row_z'][1]} with fronts at z {s['south_fronts_z']}. The walkway runs between them at z {s['walkway_z'][0]}..{s['walkway_z'][1]}. {s['special']}.")
w(f"\n**Where the stable horses stand.** These are the stall positions in the world property `harrys_yard.boxes`: " + '; '.join(xyz(b) for b in R['stall_positions_from_world_prop']) + '.')
sh = R['stable_horses']
w(f"\nThe 17 yard horses are {', '.join(sh['names'])}. Rule: {sh['rule']}. When they're out and about, these horses stand at fixed spots (relative x,z): " + ', '.join(f"{k} {v[0]},{v[1]}" for k, v in sh['out_and_about_rel'].items()) + '.')
w(f"\nThe world stores {sh['phill_horse_entities_total']} add-on horses. The ones with name tags (Harry's own horses included) stand at: " + '; '.join(f"{a['name']} {xyz(a['pos'])}" for a in sh['named_horse_entities_stored_in_world']) + '.')
w(f"\n**Jobs Board:** {xyz(R['buildings'][7]['at'])}, facing west. Its jobs are feed, water, groom 3 horses, muck out, ride, turn out, and say goodnight.")
w(f"\n**Farrier:** {R['farrier']['npc']}")
w(f"\n**Wild herds (from the yard code):** a herd of 5 at {xyz(R['wild_herds_in_yard_code']['herd_5'])} and a herd of 3 at {xyz(R['wild_herds_in_yard_code']['herd_3'])}.")
d = R['doors_gates_stalls']
w(f"\n**Doors, gates and stalls.** The add-on stores every door Harry placed, {len(d['door_keys_from_world'])} in all: " + '; '.join(xyz(x) for x in d['door_keys_from_world']) + f". Tack racks: {'; '.join(xyz(x) for x in d['rack_keys'])}. Registered show jumps: {'; '.join(xyz(x) for x in d['jump_registry'])}. Award (rosette) block: {xyz(d['award'][0]) if d['award'] else 'none'}.")
w("\n**Harry's own additions:**")
for a in R['harrys_own_additions']:
    w(f"- {a['name']}: " + (f"x {a['bbox_xz'][0]}..{a['bbox_xz'][2]}, z {a['bbox_xz'][1]}..{a['bbox_xz'][3]}" if 'bbox_xz' in a else xyz(a.get('at', ''))) + (f", floor y {a['floor_y']}" if 'floor_y' in a else '') + f". {a.get('evidence', a.get('note', ''))}")
w(f"\nThe voxel copy of the whole yard area is {R['voxel_export']}.\n")
hc = R['horseshoe_creek']
w('### Horseshoe Creek\n')
w(f"This is a second stables complex 500 m east of the yard. It's centred on {xyz(hc['centre_cross'])} with a traced circle of radius {hc['circle_radius']}. {hc['source']}. {hc['note']}\n")
w('![Horseshoe Creek plan](data/plans/hv_horseshoe_creek_top.png)\n')
for k, v in hc['features_from_plan_scan'].items():
    if isinstance(v, dict): w(f"- **{k.replace('_', ' ')}:** " + ', '.join(f"{kk} {('x '+str(vv[0])+'..'+str(vv[2])+', z '+str(vv[1])+'..'+str(vv[3])) if kk=='bbox_xz' else vv}" for kk, vv in v.items()))
    else: w(f"- **{k.replace('_', ' ')}:** {v}")
w(f"- **NPCs:** {len(hc['npcs'])} add-on NPC figures at " + '; '.join(xyz(a['pos']) for a in hc['npcs']) + '.\n')
# 4
B = S['builds']
w('## 4. Builds\n')
w(B['note'] + ' Every row below has a voxel file in `data/vox/`.\n')
w('| priority | name | box min → max | purpose | interior matters | main materials |'); w('|---|---|---|---|---|---|')
for b in B['exported']:
    w(f"| {b['priority']} | {b['name']} | {xyz(b['bbox']['min'])} → {xyz(b['bbox']['max'])} | {b['purpose']} | {'yes' if b['interior_matters'] else 'mostly outside'} | {', '.join(n for n, _ in b['main_materials'][:7])} |")
w('\nPlans of the biggest builds are in `data/plans/`: the palace, Tidecrown, Stormcrown and the world tree.\n')
w('**Other named sites** (sites file; boxes in spec.json builds.sites_with_boxes): ' + ', '.join(f"{s['name']}{' ×'+str(s['count']) if s['count'] > 1 else ''}" for s in B['other_named_sites']) + '.\n')
w('**Repeated groups:** ' + '; '.join(f'{k}: {v}' for k, v in B['repeated_build_groups'].items()) + '. ' + B['old_kingdom_footprints_note'] + '\n')
w("Entrances: I didn't list them per build by hand. The doors and openings are in the voxel data, as door, trapdoor and gate blocks with their facing. The teleport spot for each place (section 9) is where you arrive, which is normally at its entrance.\n")
# 5
I = S['floating_islands']
w('## 5. Floating islands\n')
cn = I['counts']
w(f"{cn['in_world']} islands are in the world, from {cn['generated_rows']} generated rows. By kind: " + ', '.join(f'{k} {v}' for k, v in cn['by_kind_in_world'].items()) + '. By theme: ' + ', '.join(f'{k} {v}' for k, v in cn['by_theme_in_world'].items()) + '.\n')
r = I['rules']
w(f"- **Placement:** {r['placement']}")
for k, v in r['kinds'].items(): w(f"- **Kind {k}:** {v}")
w(f"- **Shape:** {r['shape_detail']}")
w(f"- **Themes:** {r['themes']}")
w('- **Named floating islands:** ' + '; '.join(f"{n['name']} " + (xyz(n['bbox'][:3]) + ' → ' + xyz(n['bbox'][3:]) if 'bbox' in n else (xyz(n['centre']) + f" R {n['R']}" if 'centre' in n else xyz(n.get('perch', n.get('note', ''))))) for n in I['named_floating_islands']))
w(f"- **Vine strands:** {I['vine_strands']['in_world']} in the world, out of {I['vine_strands']['count']} generated. {I['vine_strands']['shape']}.")
w(f"- **Rock rings:** {I['rock_rings']['count']} floating stone rings; columns {I['rock_rings']['columns']}.")
w(f"- **Bridges, walkways and ladders:** {I['bridges_walkways_ladders']}")
w(f"- Data: {I['file']}; strands and rings in data/strands_rings.json. For exact shapes, use `float_bottom.png` and `height_top_any.png`.\n")
# 6
Wt = S['water']
w('## 6. Water\n')
w(f"- **Sea:** {Wt['sea']}")
w(f"- **Rivers:** {Wt['rivers']}")
w('- **Lakes:** ' + '; '.join(f"{k} {xyz(v) if isinstance(v, list) and len(v) == 3 else (xyz(v[:3])+' → '+xyz(v[3:]) if isinstance(v, list) else v)}" for k, v in Wt['lakes'].items()))
w('- **Waterfalls:**')
for k, v in Wt['waterfalls'].items():
    if isinstance(v, list) and v and isinstance(v[0], dict): v = '; '.join(f"{p['x']},{p['z']}" for p in v)
    elif isinstance(v, list) and len(v) == 6: v = xyz(v[:3]) + ' → ' + xyz(v[3:])
    elif isinstance(v, list): v = xyz(v)
    w(f'  - {k}: {v}')
dh = Wt['drowned_harbour']
w(f"- **Drowned Harbour:** the region box is {','.join(map(str, dh['region_bbox']))}. The town is centred at {xyz(dh['town_centre'])} (radius {dh['radius']}), and the conduit shrine is at {xyz(dh['conduit_shrine'])}, with the shard at {xyz(dh['shard'])}. Build box: {xyz(dh['build_bbox'][:3])} → {xyz(dh['build_bbox'][3:])}. It is a drowned stone harbour town in a south-east bay, lit by the conduit.")
w(f"- Map: {Wt['water_mask']}.\n")
# 7
T = S['trees_plants']
w('## 7. Trees and plants\n')
w('**Leaf volume by species** (top-surface blocks plus blocks in the exported builds): ' + ', '.join(f'{s} {n:,}' for s, n in T['leaf_species_volume']) + '.\n')
w('**Top surface blocks by area:**')
for k, v in T['by_area'].items(): w(f"- {k}: " + ', '.join(f'{n} {c:,}' for n, c in v))
w(f"\n- **Island themes:** {T['island_themes']}")
w('- **Giant trees:** ' + '; '.join(f"{k} {xyz(v[:3])+' → '+xyz(v[3:]) if isinstance(v, list) and len(v) == 6 else xyz(v)}" for k, v in T['giant_trees'].items()))
w(f"- **Home Vale:** {T['home_vale']}")
w('- **Flower edging per hack:** ' + ', '.join(f'{k} {v}' for k, v in T['flower_edging_per_hack'].items()))
w(f"- Every grass, flower and plant in the world is a top block in {T['meadow_maps']}.\n")
# 8
Pp = S['paths']
w('## 8. Paths, roads and tracks\n')
w('### Home Vale hacks (signposted rides from the yard)\n')
w('| hack | colour | start | gateway | end | points |'); w('|---|---|---|---|---|---|')
for hk in Pp['home_vale_hacks']: w(f"| {hk['name']} ({hk['sub']}) | {hk['colour']} | {xyz(hk['start'])} | {xyz(hk['gate'])} | {xyz(hk['end'])} | {len(hk['polyline_xyz'])} (full polyline in spec.json) |")
w(f"\nThe trailhead is at {xyz(Pp['trailhead'])}. The Home Vale road polylines are in spec.json under paths.home_vale_roads.\n")
rt = Pp['ride_there_road_graph']
w(f"**Ride There road graph** (the add-on's golden-leaf guide): {rt['nodes']} nodes and {rt['edges']} edges, all with x,y,z, in spec.json.\n")
rw = Pp['railway']
w(f"### {rw['name']}\n{rw['note']}\n")
w('| station | at x,z | ground y | platform y | note |'); w('|---|---|---|---|---|')
for k, v in rw['stations'].items(): w(f"| {k} | {xyz(v['at'])} | {v.get('ground')} | {v.get('Ys')} | {v.get('sub', '')} |")
w('\n| line | from | to | tracks | cells per track |'); w('|---|---|---|---|---|')
for k, v in rw['lines'].items(): w(f"| {k} | {v['A']} | {v['B']} | {v['tracks']} | {v['cells']} |")
w(f"\nEvery rail cell is in {rw['tracks_file']}.\n")
w(f"**Stormfall roads** run from the camp to each region as polylines; Stormfall also has a canyon minecart line (spec.json paths.stormfall_*).\n")
w(f"**Zip lines:** there are {Pp['zip_lines']['count']} zip lines between {len(Pp['zip_lines']['anchors'])} anchors. {Pp['zip_lines']['note']}. The full list is in spec.json.\n")
w(f"**Washington's real roads:** {Pp['washington_real_roads']}\n")
# 9
G = S['gameplay']
w('## 9. Gameplay places\n')
w(f"- **Spawn:** {xyz(G['spawn'])}.")
hb = G['horsebox_trips']
w(f"- **Horsebox trips (add-on):** beach {xyz(hb['beach']['at'])} ({hb['beach']['note']}); forest {xyz(hb['forest']['at'])} ({hb['forest']['note']}).")
w(f"- **Add-on blocks:** {G['addon_blocks']['zip_anchor (phill:zip_anchor)']} zip anchors, and the Jobs Board at {xyz(G['addon_blocks']['jobs_board'])}. There are also many add-on fences, doors, troughs and jumps in the yard voxels; their ids start with phill:.")
n = G['npcs']
w(f"- **NPCs:** Fran the Farrier (section 3); {len(n['add_on_npc_entities'])} NPC figures at Horseshoe Creek; {n['villagers']} villagers and {n['wandering_traders']} wandering traders (mostly in the Old Kingdom). {n['quests']}")
wh = G['wild_herds']
w(f"- **Wild herds:** the world stores {wh['vanilla_horse_entities']} wild (vanilla) horses. Count by land id: " + ', '.join(f'L{k} {v}' for k, v in sorted(wh['by_land'].items(), key=lambda kv: -kv[1])) + f". The Stormfall Wild Plain corral is at {xyz(wh['stormfall_corral'])}.")
w(f"- **Chests:** {len(G['chests'])} stocked activity chests (wind charges, elytra, glow seeds and so on), with full contents in spec.json.")
w(f"- **Signs:** {len(G['signs'])} signs with text and position in spec.json. They cover station instructions, activity rules, trail signposts and Stormfall signs.")
w(f"- **Safe zones:** {len(G['safe_zones']['rescue_zones_json'])} boxes. {G['safe_zones']['meaning']}.\n")
w('### Teleport places (Horse Guide → Teleport)\n')
w('| name | what | at x,y,z | land |'); w('|---|---|---|---|')
for p in G['teleport_places']: w(f"| {p['name']} | {p.get('sub', '')} | {xyz(p['at'])} | L{p.get('land')} |")
w('\n### Activities\n')
w('| name | what | at |'); w('|---|---|---|')
for p in G['activities']: w(f"| {p['name']} | {p.get('sub', '')} | {xyz(p['at'])} |")
w('')
# 10
w('## 10. Known problems and unfinished work\n')
for k in S['known_issues']: w(f'- {k}')
w('')
# 11
As = S['assets']
w('## 11. Assets for a hyperreal rebuild\n')
w(f"**Licences first.** {As['licence_rule']}\n")
w(f"**How to fetch.** {As['how_to_fetch']}\n")
w('### Materials (every block type, grouped)\n')
w('Areas are top-surface square metres across the whole world. Voxels are the counts inside the exported build boxes (that count includes the land round each build).\n')
w('| class | real-world material | tier | top m² | build voxels | most common blocks | search terms |'); w('|---|---|---|---|---|---|---|')
for c in As['material_classes']:
    w(f"| {c['class']} | {c['material']} | {c['tier']} | {c['top_surface_m2']:,} | {c['voxels_in_exported_builds']:,} | {', '.join(b for b, _ in c['top_blocks'][:8])} | {', '.join(c['search'] or [])} |")
w('\n### Models\n')
for m in As['model_list']:
    extra = m.get('items') or m.get('species') or ''
    if isinstance(extra, list): extra = ', '.join(extra)
    if 'counts' in m: extra = ', '.join(f'{k} {v}' for k, v in list(m['counts'].items())[:25])
    w(f"- **{m['what']}** ({m.get('tier', '')}): {extra}. {m.get('note', '')}")
w(f"\n{As['block_to_texture_note']}\n")
w("**Hyperreal recipe, per layer:**\n- Terrain: build a mesh from `height_ground.png` and `height_top_solid.png`. Splat the material using `material_top_solid.png` mapped to the classes above (grass, soil, rock, sandstone, sand, snow, moss). Floating islands are separate meshes: the solid between `float_bottom` and `height_top_solid` wherever `float_bottom` > 0. The voxel boxes give exact shapes near builds.\n- Water: one ocean plane at y −56 with depth taken from `height_ground`. Lakes and rivers come from `water_mask.png` and `height_top_any`. Use a shader for water, not a texture.\n- Vegetation: scatter instanced tree, grass and flower models where the top block is leaves, grass or a flower, picking species from the block id.\n- Builds: re-model them from the voxel boxes. Swap block faces for PBR materials and replace stairs, slabs, fences and doors with real geometry, using the block states for orientation.\n- Lights: put warm amber point lights at lantern, froglight and campfire blocks, and emissive glow plants at night. That matches Phill's 'cosy at night' aim.\n")
# 12
w('## 12. Data files and formats\n')
for k, v in S['data_files'].items(): w(f'- `data/{k}`: {v}')
w('\nAll heights are stored as y + 64, so 0 means none and 1 means y −63. The maps use a 2-block grid whose first pixel is x −4000, z −5000; each column steps +x and each row steps +z. Each voxel box is raw little-endian uint16 compressed with gzip. Read it like this:\n')
w('```python\nimport gzip, json, numpy as np\nm = json.load(open("data/vox/tree.json"))\nsx, sy, sz = m["size"]\nA = np.frombuffer(gzip.open("data/vox/tree.u16.gz").read(), "<u2").reshape(sy, sz, sx)  # A[y][z][x]\nname = m["palette"][A[10, 5, 7]]   # block at origin + (7, 10, 5)\n```\n')
open('/tmp/spec/out/SPEC.md', 'w').write('\n'.join(o))
print(len('\n'.join(o)) // 1024, 'KB')
