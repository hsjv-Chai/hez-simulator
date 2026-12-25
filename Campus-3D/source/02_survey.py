"""Sparse multi-view survey of the four DJI video sequences, entirely offline.
Run this with the external CPython dependencies, not Blender's bundled interpreter.
Input files in <work>/frames named clip_milliseconds.jpg.
"""
from pathlib import Path
import sys, itertools, time
import pycolmap as c

base = Path(sys.argv[1])
frames, work = base/'frames', base/'work'
work.mkdir(parents=True, exist_ok=True)
db = work/'survey.db'
names = sorted(p.name for p in frames.glob('*.jpg'))
series = {i:[n for n in names if n.startswith(str(i)+'_')] for i in (124,130,134,138)}
ts = lambda name: int(name[4:-4])*.001
cores = 6
c.logging.minloglevel = c.logging.INFO
print('Observations:',{k:len(v) for k,v in series.items()},flush=True)

def extract():
    reader = c.ImageReaderOptions(camera_model='SIMPLE_RADIAL',default_focal_length_factor=.715)
    opts = c.FeatureExtractionOptions(num_threads=cores,max_image_size=2304,use_gpu=False)
    opts.sift.first_octave=0
    opts.sift.peak_threshold=.0034
    opts.sift.max_num_features=5900
    c.extract_features(db,frames,camera_mode=c.CameraMode.SINGLE,reader_options=reader,extraction_options=opts,device=c.Device.cpu)

def match():
    entries=set()
    for seq in series.values():
        for d in [1,2,3,5,8,13,21,34,55]:
            for a,b in zip(seq,seq[d:]):entries.add((a,b))
    def selected(i,lo,hi,step):
        return [j for j in series[i] if lo<=ts(j)<=hi][::step]
    # Cross-flight correspondences at the high-rise, western buildings, gymnasium
    # and the administrative arcade strengthen links between independent paths.
    for left,right in [
        ((138,9,21,4),(130,0,28,5)), ((138,0,6.3,3),(124,0,60,7)),
        ((138,30,38,4),(134,0,45,10)), ((138,34,38,3),(124,60,78,3)),
        ((134,25,45,6),(124,57,78,4)),((124,0,12,4),(124,42,65,4))
    ]:
        for a,b in itertools.product(selected(*left),selected(*right)):
            entries.add(tuple(sorted((a,b))))
    pairs=work/'pairs.txt'
    pairs.write_text(''.join(a+' '+b+'\n' for a,b in sorted(entries)))
    opt=c.FeatureMatchingOptions(num_threads=cores,use_gpu=False)
    opt.sift.max_ratio=.786
    verify=c.TwoViewGeometryOptions()
    verify.ransac.max_error=2.8
    verify.ransac.max_num_trials=3500
    verify.ransac.random_seed=23
    print('Pairs:',len(entries),flush=True)
    c.match_image_pairs(db,opt,c.ImportedPairingOptions(match_list_path=pairs,block_size=160),verify,device=c.Device.cpu)

def solve():
    out=work/'sparse'
    out.mkdir(exist_ok=True)
    opt=c.IncrementalPipelineOptions(num_threads=cores,random_seed=769)
    opt.min_model_size=5
    opt.min_num_matches=23
    opt.mapper.init_min_num_inliers=96
    opt.mapper.init_min_tri_angle=9
    opt.mapper.filter_max_reproj_error=2.65
    opt.mapper.filter_min_tri_angle=1.28
    opt.ba_global_frames_ratio=1.22
    opt.ba_global_points_ratio=1.22
    opt.ba_global_function_tolerance=1e-5
    opt.ba_local_function_tolerance=1e-5
    opt.ba_global_max_num_iterations=32
    opt.ba_local_max_num_iterations=14
    opt.ba_global_max_refinements=2
    opt.ba_local_max_refinements=2
    opt.ba_refine_principal_point=False
    print('Solving multi-view geometry',flush=True)
    models=c.incremental_mapping(db,frames,out,options=opt)
    for k,m in models.items():
        ids=sorted(i.name for i in m.images.values() if i.has_pose)
        print('Model',k,len(ids),ids[0],ids[-1],m.num_points3D(),m.compute_mean_reprojection_error())
        print(m.cameras)
        m.export_PLY(out/('local_'+str(k)+'.ply'))
if __name__=='__main__':
    todo=sys.argv[2:] or ['extract','match','solve']
    for task in todo:
        start=time.time()
        globals()[task]()
        print(task,'took',int(time.time()-start),'seconds',flush=True)
