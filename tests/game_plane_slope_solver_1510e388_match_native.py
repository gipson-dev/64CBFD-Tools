"""Actual root and complete caller C, typed two-unit ABI, exact original guest wires."""
from tools.experiments.game_plane_slope_solver_1510e388_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
def main():
    dest=O/'native-v34.json';assert not dest.exists()
    for n in('vectors-v32','callers-v25','owner-sdk-v18','literal-v22'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    meta=json.loads((O/'vectors-v32.json').read_bytes());assert sha(O/'native-v32-vectors.inc')==meta['vector_SHA256']and sha(O/'native-schema-v32.json')==meta['schema_SHA256'];schema=json.loads((O/'native-schema-v32.json').read_bytes())
    root=definition((O/'candidate-v9.c').read_text(),FN);parent=definition((B/'conker/src/game/generated_13BB20.c').read_text(),'func_1510F820');header='#include <ultra64.h>\ns32 func_1510E388(void *,void *,f32 *,f32 *);\nf32 sqrtf(f32);\nextern f32 D_800A2D9C;\n'
    declarations='static const struct Field fields[]={'+','.join('{%d,%d}'%tuple(v)for v in schema['fields'])+'};\n'
    declarations+='static const u32 pages[]={'+','.join('0x%08Xu'%p for p in schema['pages'])+'};\n'
    for name,value in {'POINTERS_ADDR':schema['pointer_table'],'PACKED_ADDR':schema['packed'],'OUTPUT_ADDR':schema['output'],'SCALE_ADDR':schema['scale']}.items():declarations+='#define %s 0x%08Xu\n'%(name,value)
    runtime=(O/'native_runtime_v34.c.in').read_text().replace('SCHEMA',declarations);fields=['-Wl,--defsym,D_800A2D9C=0x%08X'%schema['scale']]
    def flags(opt,lto):return native_command(opt)+['-fno-builtin','-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-Werror=lto-type-mismatch']+(['-flto']if lto else[])
    def runtime_object(label,opt,lto):
        p=O/('native-v34-runtime-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_bytes(runtime.encode());q=subprocess.run(flags(opt,lto)+['-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1000:]+q.stderr[-6000:]);return obj
    def run(label,body,caller,opt,lto,obj):
        p=O/('native-v34-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();p.write_bytes((header+'__attribute__((noinline,noclone)) '+body+'\n__attribute__((noinline,noclone)) '+caller+'\n').encode())
        q=subprocess.run(flags(opt,lto)+['-o',str(exe),str(p),str(obj),*fields],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1000:]+q.stderr[-6000:])
        q=subprocess.run([str(exe)],capture_output=True,timeout=60);assert not q.stdout;diagnostic=list(struct.unpack('<6I',q.stderr))if len(q.stderr)==24 else None;return q.returncode,diagnostic,sha(exe)
    profiles=[]
    for opt in('-O0','-O2','-O3'):
        lto=opt!='-O0';result=run(opt[1:],root,parent,opt,lto,runtime_object(opt[1:],opt,lto));print(json.dumps(dict(stage='native_profile',profile=opt,cases=meta['cases'],exit=result[0],diagnostic=result[1])),flush=True);assert result[0]==0 and result[1]is None
        profiles.append(dict(profile=opt,LTO=lto,cases=meta['cases'],exit=result[0],binary_SHA256=result[2],diagnostics=0))
    obj=runtime_object('controls','-O2',False);controls={
      'signed_X':('(s32)b[0] - a[0]','(s32)(u16)b[0] - (u16)a[0]'),
      'packed_precedence':('if (packedVertices != NULL)','if (indirectVertices != NULL)'),
      'packed_stride':(' * 6)',' * 8)'),
      'indirect_last_vertex':('((s16 **)indirectVertices)[last]','((s16 **)indirectVertices)[next]'),
      'first_edge_Y':('(s32)b[1] - a[1]','(s32)b[2] - a[2]'),
      'index_wrap':('if (j != 2)','if (j != 1)'),
      'first_attempt_rejected':('if (i == 6) accepted = 2;','if (i == 1) accepted = 2;'),
      'denominator_sign':('(right - left)','(left - right)'),
      'numerator_component':('x2 * y1 - x1 * y2','x2 * y2 - x1 * y2'),
      'first_divisor':('(y2 - result * z2) / x2','(y2 - result * z2) / x1'),
      'failed_first_value':('*first = 0.0f;','*first = 1.0f;'),
      'success_return':('return 1;','return 0;')};killed=[]
    for name,(a,b)in controls.items():
        assert a in root,(name,a);result=run('bad-'+name,root.replace(a,b),parent,'-O2',False,obj);assert result[0]!=0,(name,'Control survived');killed.append(dict(name=name,exit=result[0],diagnostic=result[1]));print(json.dumps(killed[-1]),flush=True)
    for name,a,b in [('caller_fallback','*directionA = 1.0f;','*directionA = 0.0f;'),('caller_component','*rawA = first;','*rawA = second;'),('caller_scale','length *= D_800A2D9C;','length += D_800A2D9C;'),('caller_input_lanes','func_1510E388(indirectVertices, packedVertices','func_1510E388(packedVertices, indirectVertices')]:
        assert a in parent,name;result=run('bad-'+name,root,parent.replace(a,b),'-O2',False,obj);assert result[0]!=0,(name,'Control survived');killed.append(dict(name=name,exit=result[0],diagnostic=result[1]));print(json.dumps(killed[-1]),flush=True)
    row=dict(passed=True,cases_per_profile=meta['cases'],positive_executions=3*meta['cases'],direct_cases_per_profile=meta['direct_cases'],complete_parent_cases_per_profile=meta['complete_parent_cases'],profiles=profiles,two_typed_translation_units=True,actual_root_and_complete_parent_C_verbatim_except_noinline_attributes=True,strict_aliasing_UBSan_O2_O3_LTO_and_fatal_cross_unit_type_mismatch=True,exact_original_guest_full_public_wires_without_masks_or_hashes=True,process_private_NOREPLACE_pages=len(schema['pages']),native_typed_object_domain_only=True,mixed_type_and_private_frame_aliases_qualified_in_guest_only=True,effective_C_and_caller_controls=killed,source_SHA256=sha(O/'candidate-v9.c'),vector_SHA256=meta['vector_SHA256'],source_installed=False,matching_credit=0,hardware_and_FCSR_not_claimed=True)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('profiles','effective_C_and_caller_controls')}),flush=True)
if __name__=='__main__':main()
