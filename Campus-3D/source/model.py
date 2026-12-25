"""Build the editable geometry, independent of the Blender interpreter."""
from geo import *
import importlib,time
modules=['entrance','teaching','north','athletics','west','garden','grounds','planting','fixtures','context','mobility']
if __name__=='__main__':
    chosen=sys.argv[2:] or modules
    for i,name in enumerate(chosen):
        if not (root/'source'/(name+'.py')).exists():continue
        print('Building',name,flush=True);start=time.perf_counter()
        rng.seed(431+modules.index(name)*278)
        importlib.import_module(name).build()
        print('Ready',name,round(time.perf_counter()-start,2),'s, assemblies',len(blocks),flush=True)
    export(Path(sys.argv[1])/'ready')
