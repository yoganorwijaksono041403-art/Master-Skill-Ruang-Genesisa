import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor
def J(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60))
def dl(u,p):
    if os.path.exists(p) and os.path.getsize(p):return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=100).read();open(p,'wb').write(b)
def one(a):
    k,n=a
    try:
        f=J('https://api.polyhaven.com/files/'+n)
        if k=='h':
            r=f['hdri'].get('4k' if n in('4k',) else '2k');dl(r['hdr']['url'],f'ph/hdri/{n}.hdr')
        elif k=='m':
            r=f['gltf']['1k']['gltf'];dl(r['url'],f'ph/models/{n}/{n}.gltf')
            for p,x in r.get('include',{}).items():dl(x['url'],f'ph/models/{n}/{p}')
        else:
            for m,o in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
                if m in f:dl(f[m]['1k']['jpg']['url'],f'ph/tex/{n}/{o}.jpg')
        return n,'ok'
    except Exception as e:return n,repr(e)[:80]
M='chess_set dining_chair_02 modern_arm_chair_01 mid_century_lounge_chair hanging_industrial_lamp industrial_pipe_lamp caged_hanging_light potted_plant_01 potted_plant_02 potted_plant_04 pachira_aquatica_01 wooden_display_shelves_01 CoffeeCart_01 round_wooden_table_01 round_wooden_table_02 coffee_table_round_01 WoodenTable_01 tea_set_01 fancy_picture_frame_01 hanging_picture_frame_01 hanging_picture_frame_02 book_encyclopedia_set_01 decorative_book_set_01 wall_clock sofa_02 bar_chair_round_01 CashRegister_01 croissant carrot_cake street_lamp_01 street_lamp_02 modular_street_seating planter_box_01 water_manhole_cover fire_hydrant covered_car trashbag exterior_aircon_unit security_camera_01 rollershutter_door rollershutter_window_01 modular_urban_apartments_facade GothicBed_01 old_bed_frame classic_laptop cardboard_box_01 throw_pillows_01 side_table_01 ornate_mirror_01 modern_wooden_cabinet painted_wooden_nightstand hamburger_buns modern_ceiling_lamp_01 ClassicNightstand_01 brass_vase_01 ceramic_vase_02 potted_plant_02 round_spectacles strawberry_chocolate_cake jug_01 concrete_road_barrier wicker_basket_01 plastic_bottle_gallon office_notepads drawer_cabinet standing_chalkboard_01 menu metal_trash_can'.split()
H='potsdamer_platz modern_buildings_night shanghai_bund moonless_golf neon_photostudio cobblestone_street_night dikhololo_night rogland_clear_night satara_night hansaplatz wide_street_01 leadenhall_market urban_street_04 lythwood_room st_fagans_interior brown_photostudio_02'.split()
T='asphalt_02 asphalt_04 aerial_asphalt_01 asphalt_track wood_floor laminate_floor_02 herringbone_parquet dark_wooden_planks brick_wall_001 red_brick_03 dark_brick_wall concrete_wall_008 grey_plaster beige_wall_001 white_plaster_02 painted_plaster_wall concrete_floor_02 concrete_floor_worn_001 fabric_pattern_07 denim_fabric leather_white fabric_leather_02 brown_leather concrete_pavement brick_pavement_02 rectangular_concrete_pavers wood_table_001 oak_veneer_01 plywood black_painted_planks quatrefoil_jacquard_fabric cotton_jersey bi_stretch denmin_fabric_02 rough_linen'.split()
L=[('m',x) for x in dict.fromkeys(M)]+[('h',x) for x in H]+[('t',x) for x in T]
with ThreadPoolExecutor(24) as e:
    r=list(e.map(one,L))
print([x for x in r if x[1]!='ok']);print(sum(x[1]=='ok' for x in r))
