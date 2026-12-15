import json, glob, re, collections
cnt = collections.Counter(); where = collections.defaultdict(set)
for f in glob.glob('/tmp/spec/vox/*.json'):
    m = json.load(open(f))
    for n, c in zip(m['palette'], m['counts']):
        b = n.split('[')[0]
        if c: cnt[b] += c; where[b].add(m['name'])
F = json.load(open('/tmp/spec/out/facts.json'))
top = dict(F['top_blocks_world'])
allb = set(cnt) | set(top)
WOODS = ['pale_oak', 'dark_oak', 'oak', 'spruce', 'birch', 'jungle', 'acacia', 'mangrove', 'cherry', 'bamboo', 'crimson', 'warped', 'azalea']
R = [  # (regex, class, real material, tier, search terms, kind)
 (r'^(air|cave_air|light_block.*|structure_void|barrier|moving_block)$', None, None, None, None, None),
 (r'_ore$|^infested|ore_block|^(coal|lapis|redstone|diamond|emerald)_block$|soul_sand|bone_block', 'rock', None, None, None, None),
 (r'^(leaves|leaves2|azalea|flowering_azalea|mangrove_propagule)$', 'foliage', None, None, None, None),
 (r'^(log|log2|wood)$', 'bark', None, None, None, None),
 (r'^(tallgrass|double_plant|bamboo|wheat|carrots|potatoes|beetroot|nether_sprouts|web)$', 'small_plants', None, None, None, None),
 (r'^(planks|fence|trapdoor|cobblestone_wall|bamboo_block|.*_wall)$', 'timber_and_props', None, None, None, None),
 (r'^(slime|honey_block)$', 'props', None, None, None, None),
 (r'lava', 'lava', 'Lava (only in old underground / Stormfall)', 'shader', ['lava'], 'shader'),
 (r'water|bubble_column', 'water', 'Sea, lagoon, lake, river and waterfall water', 'shader', ['ocean water normal map', 'foam texture', 'caustics'], 'shader'),
 (r'^(grass_block|grass)$', 'grass_ground', 'Grass meadow ground', 'A (terrain)', ['grass ground', 'forest ground grass', 'meadow'], 'texture'),
 (r'short_grass|tall_grass|^fern|large_fern|bush|dead_?bush|leaf_litter|seagrass|kelp|vine|moss_carpet|lily|spore|hanging_roots|dripleaf|sea_pickle|cactus|sugar_cane|sweet_berry|glow_lichen|firefly', 'small_plants', 'Grass tufts, ferns, bushes, vines, water plants', 'B (instanced)', ['grass clump', 'fern', 'ivy', 'kelp', 'water lily', 'cactus'], 'model'),
 (r'tulip|poppy|dandelion|daisy|cornflower|allium|orchid|bluet|lily_of_the_valley|peony|rose|lilac|sunflower|torchflower|pitcher|pink_petals|wildflowers|azure|flower(?!_pot)|eyeblossom|cactus_flower', 'flowers', 'Wild flowers (meadows, hack-trail edging)', 'B (instanced)', ['wild flowers', 'poppy', 'daisy', 'tulip', 'cornflower', 'lavender'], 'model'),
 (r'_leaves', 'foliage', 'Tree canopies (species = block prefix)', 'A/B (tree models)', ['<species> tree', 'tree leaves atlas'], 'model'),
 (r'_log$|_wood$|_stem$|_hyphae$|stripped_|mangrove_roots|muddy_mangrove', 'bark', 'Tree trunks and branches (species = prefix)', 'A/B', ['<species> bark', 'tree trunk'], 'texture+model'),
 (r'^(dirt|coarse_dirt|podzol|rooted_dirt|dirt_with_roots|mud|packed_mud|farmland|grass_path|dirt_path|mycelium)$', 'soil', 'Soil, forest floor, mud, footpaths', 'A (terrain)', ['forest ground', 'dirt path', 'mud', 'soil'], 'texture'),
 (r'^(sand|red_sand|suspicious_sand)$', 'sand', 'Beach and dune sand', 'A (terrain)', ['sand', 'beach sand', 'red sand'], 'texture'),
 (r'sandstone|terracotta|hardened_clay', 'sandstone', 'Tan/orange streaked sandstone cliffs (and painted terracotta on builds)', 'A (terrain)', ['sandstone cliff', 'rock face sandstone', 'layered rock'], 'texture'),
 (r'^(stone|andesite|diorite|granite|tuff|deepslate|calcite|dripstone_block|cobbled_deepslate|smooth_basalt|basalt|blackstone|cobblestone|mossy_cobblestone|gravel|clay|bedrock|pointed_dripstone|amethyst_block|budding_amethyst|obsidian|crying_obsidian|magma|netherrack)$', 'rock', 'Rock, cliffs, cave walls, gravel', 'A (terrain)', ['rock face', 'cliff rock', 'granite', 'gravel', 'limestone'], 'texture'),
 (r'moss_block|moss', 'moss', 'Moss cover on rock and roots', 'A (terrain)', ['moss', 'mossy rock'], 'texture'),
 (r'snow|powder_snow|ice', 'snow_ice', 'Snow caps, ice, frozen falls', 'A (terrain)', ['snow', 'ice'], 'texture'),
 (r'_planks|_slab|_stairs|_fence|_door|_trapdoor|_sign|_button|_pressure_plate|bookshelf|barrel|crafting_table|ladder|scaffolding|composter|lectern|loom|hay_block|_hanging_sign', 'timber_and_props', 'Timber cladding, floors, fences, doors, stairs (and the slab/stair forms of stone)', 'A/B', ['wood planks', 'wooden floor', 'timber cladding', 'wooden fence'], 'texture+model'),
 (r'concrete|wool|carpet|_bed$', 'painted_render_fabric', 'Painted render, concrete, fabric', 'B', ['painted plaster', 'concrete', 'fabric'], 'texture'),
 (r'brick|quartz|prismarine|purpur|polished_|smooth_|chiseled|cut_|tiles|stone_bricks|end_stone|mud_bricks|resin', 'masonry', 'Masonry: bricks, quartz, prismarine, polished stone', 'A/B', ['brick wall', 'stone wall', 'marble', 'tiles'], 'texture'),
 (r'glass|pane', 'glass', 'Glass (windows, the undersea rail tubes)', 'shader', ['glass'], 'shader'),
 (r'copper|iron|gold|chain|anvil|cauldron|bell|lightning_rod|hopper|rail', 'metal', 'Metal: copper roofs, iron, rails, chains', 'A/B', ['copper', 'rusty metal', 'railway track'], 'texture+model'),
 (r'lantern|froglight|glowstone|shroomlight|sea_lantern|torch|candle|campfire|end_rod|redstone_lamp|beacon|conduit|amethyst_cluster|glow_', 'lights', 'Light sources: lanterns, glow blocks, torches, campfires', 'A (emissive)', ['lantern', 'campfire'], 'model+light'),
 (r'chest|furnace|smoker|barrel|bed|banner|flower_pot|armor_stand|item_frame|skull|head|decorated_pot|jukebox|enchanting|grindstone|stonecutter|cartography|fletching|smithing|brewing|beehive|bee_nest|cake|lever|daylight|noteblock|observer|piston|dispenser|dropper|target|tnt|spawner|frame|bookshelf', 'props', 'Props: chests, furnaces, beds, beehives, skulls, pots', 'B', ['chest', 'barrel', 'beehive', 'pot'], 'model'),
 (r'coral|sponge|sea|turtle|frogspawn|egg', 'reef', 'Coral reef and sea life', 'B', ['coral'], 'model'),
 (r'mushroom|fungus|nylium|wart|roots|sculk|shroom', 'fungi', 'Mushrooms, glow fungi, nether-style glow plants', 'B', ['mushroom'], 'model'),
 (r'^phill:', 'addon_blocks', "Harry's Equestrian custom blocks (fences, jumps, troughs, signs, zip anchors): Phill's own models in the add-on resource pack", 'A (own models)', [], 'own'),
]
out = collections.defaultdict(lambda: {'blocks': collections.Counter(), 'top_m2': 0, 'build_voxels': 0})
unk = collections.Counter()
for b in allb:
    for rx, cl, *_ in R:
        if re.search(rx, b):
            if cl:
                out[cl]['blocks'][b] += cnt.get(b, 0) + top.get(b, 0); out[cl]['top_m2'] += top.get(b, 0); out[cl]['build_voxels'] += cnt.get(b, 0)
            break
    else:
        unk[b] += cnt.get(b, 0) + top.get(b, 0)
meta = {cl: dict(material=mat, tier=tier, search=s, kind=k) for _, cl, mat, tier, s, k in R if cl and mat}
res = []
for cl, d in sorted(out.items(), key=lambda kv: -(kv[1]['top_m2'] * 4 + kv[1]['build_voxels'])):
    res.append({'class': cl, **meta[cl], 'top_surface_m2': d['top_m2'], 'voxels_in_exported_builds': d['build_voxels'],
                'blocks': [b for b, _ in d['blocks'].most_common()], 'top_blocks': d['blocks'].most_common(12)})
species = collections.Counter()
for b in allb:
    if b.endswith('_leaves'):
        species[b.replace('_leaves', '')] += cnt.get(b, 0) + top.get(b, 0)
json.dump({'classes': res, 'unclassified': unk.most_common(), 'leaf_species': species.most_common()}, open('/tmp/spec/out/assets_raw.json', 'w'), indent=0)
print(len(allb), [ (r['class'], r['top_surface_m2'], r['voxels_in_exported_builds']) for r in res])
print('UNK', unk.most_common(40)); print(species.most_common())
