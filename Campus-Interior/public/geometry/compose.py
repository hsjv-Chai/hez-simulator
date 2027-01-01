# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply the geometry modules without running assets or making any pictures."""
import kit,metric_uv,classroom,southwalk,canteen
from kit import activate,scene,d,bpy

OUTSIDE=['natatorium','pool_conflicts','pool_seam','roofs','entrance','dorm','entrance_fix','dorm_details','plaza','arcade','bridge',
         'heqin','heqin_base','heqin_supports','field','stadium','canopy','stand_walk','timing','gym_skin','grove']

def combine(full):
    baseline=metric_uv.snapshot()
    output={}
    if full:
        import outdoor,dorm,west,gym_joint,pool_grove,backdrop_sync
        view26=backdrop_sync.original()
        dorm.KIT=kit
        output=outdoor.apply(OUTSIDE)
        activate('01')
        output['pool_grove']=pool_grove.apply()
        output['view26']=backdrop_sync.relink(view26,output['pool_grove'])
        dorm.update_report(output['entrance'],output['dorm'])
        activate('01')
        output['west']=west.activate()
        output['gym_threshold']=gym_joint.apply()
    # Release 34 was only needed to validate the input window references.
    # Drop it before any live scene memberships are computed.
    d.scenes.remove(scene('34'),do_unlink=True)
    import auditorium
    output['auditorium']=auditorium.apply(full)
    if full:
        import hall_survey
        output['hall_survey']=hall_survey.apply()
    activate('24')
    output['southwalk']=southwalk.apply()
    activate('27')
    output['canteen']=canteen.apply()
    activate('24')
    output['classroom']=classroom.apply()
    activate('01' if full else '24')
    if full:
        import door_mounts,court_seats
        output['court_seats']=court_seats.apply()
        output['door_mounts']=door_mounts.apply()
    import stage_details,south209,south_steps,east_bays
    output['stage_details']=stage_details.apply(full)
    activate('24')
    output['south209']=south209.apply(full)
    output['east_bays']=east_bays.apply(full)
    output['south_steps']=south_steps.apply(full)
    if full:
        for name in ('covered_court','gate_survey','hall_current','lake_details','location_studies',
                     'statue_survey','courtyard_studies','garden_studies','bell_survey'):
            activate('01')
            print('SURVEY',name,flush=True)
            output[name]=__import__(name).apply()
            bpy.context.view_layer.update()
    import door_studies
    output['door_studies']=door_studies.apply()
    activate('24')
    import zhongyun_stair
    output['zhongyun_stair']=zhongyun_stair.apply(full)
    output['east_bays']['checks']=east_bays.verify(full)
    import badminton_section
    output['badminton_section']=badminton_section.install(full)
    import gallery_rain,dafu,tower,annual_ring
    activate('31' if full else '24')
    output['gallery_rain']=gallery_rain.apply(full)
    output['dafu']=dafu.apply(full)
    output['tower']=tower.apply(full)
    output['annual_ring']=annual_ring.apply(full)
    for name in ('admin_yard','north_landing','garden_canopy','qian_link',
                 'heqin_stair','dorm_landing','admin_meeting','admin_hub','admin_north','admin_entry'):
        activate('31' if full else '24')
        if full and name=='north_landing':
            import admin_glazing
            admin_glazing.prepare()
        output[name]=__import__(name).apply(full)
    if full:
        import east_garden
        output['east_garden']=east_garden.apply(full)
    import teaching_roof
    output['teaching_roof']=teaching_roof.apply()
    output['teaching_roof']['checks']=teaching_roof.verify()
    activate('31' if full else '24')
    import photo_gallery
    print('GALLERY fitting',flush=True)
    gallery=photo_gallery.apply(full,output['classroom']['sections']['planes'])
    output['photo_gallery']=gallery
    gallery['checks']=photo_gallery.verify(full,gallery)
    output['gallery_rain']['checks']=gallery_rain.verify(full)
    output['zhongyun_stair']['checks']=zhongyun_stair.verify(full)
    import living_walk
    activate('31' if full else '24')
    print('LIVING WALK fitting',flush=True)
    output['living_walk']=living_walk.apply(full)
    if full:
        import lakeside
        print('LAKESIDE fitting',flush=True)
        output['lakeside']=lakeside.apply(full)
        import porch
        print('PORCH fitting',flush=True)
        output['porch']=porch.apply()
        import international
        print('INTERNATIONAL fitting',flush=True)
        output['international']=international.apply()
    import ib_interior
    output['ib_interior']=ib_interior.apply(full)
    output['metric_uv']=metric_uv.apply(before=baseline)
    activate('31' if full else '24')
    return output
