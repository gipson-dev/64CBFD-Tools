"""Two typed translation units replay exact original guest event snapshots."""
from tools.tests.game_double_bank_quad_renderer_1510e120_match_vectors import *
from tools.tests.game_double_bank_quad_renderer_1510e120_match_sdk import native_command
import re

def generated_schema():
    schema=json.loads((O/'native-schema-v32.json').read_bytes());parts=[]
    for label,rs in zip(('direct','parent'),schema['regions']):
        parts.append('static const struct Region '+label+'_regions[]={'+','.join('{0x%08Xu,%d}'%(p,n)for p,n in rs)+'};')
        parts.append('enum{'+label.upper()+'_N=%d};'%len(rs))
    parts.append('static const struct Word words[]={'+','.join('{0x%08Xu,%d,%d}'%tuple(r)for r in schema['word_map'])+'};')
    parts.append('static const u32 pages[]={'+','.join('0x%08Xu'%p for p in schema['pages'])+'};')
    for name,value in dict(DRAW_ADDR=DESC+75*52+8,AFTER_ADDR=DESC+75*52+32,ROOT_ENTRY=ENTRY,AFTER_ENTRY=AFTER,RECORD_ADDR=RECORD,SECOND_ADDR=SECOND,OUTPUT_ADDR=OUTPUT,MARK_ADDR=MARK).items():parts.append('#define %s 0x%08Xu'%(name,value))
    return '\n'.join(parts)

def fields():
    h=prefix();names=sorted(set(re.findall(r'\bD_[0-9A-F]{8}\b',h)))
    assert all(n in SYMBOLS for n in names)
    return ['-Wl,--defsym,'+n+'=0x%08X'%SYMBOLS[n]for n in names]

def diagnostic(output,label):
    lines=[s for s in output.splitlines()if 'warning:'in s or 'error:'in s]
    assert all('warning:'in s and ('uninitialized'in s)and any(n in s for n in ('alpha','modeZeroStart','modeOneStart'))for s in lines),(label,output[-5000:])
    return lines

def main():
    dest=O/'native-v33.json';assert not dest.exists()
    for n in('vectors-v32','after-address-view-v37','inventory-v25','owner-sdk-v24','callers-v30','literal-v28'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    meta=json.loads((O/'vectors-v32.json').read_bytes());assert sha(O/'native-v32-vectors.inc')==meta['vector_SHA256']and hashlib.sha256(prefix().encode()).hexdigest()==meta['prefix_SHA256']
    head=prefix();source=(O/'candidate-v13.c').read_text();root=definition(source,FN);parent_source=(B/'conker/src/game_1944C0.c').read_text();parent=definition(parent_source,'func_151674F8');range_body=definition(parent_source,'func_15168F84');after=definition((O/'native-after-view-v35.c').read_text(),'func_1510E634')
    runtime=head+'\n'+(O/'native_runtime_v33.c.in').read_text().replace('SCHEMA',generated_schema())
    def flags(opt,lto):return native_command(opt)+['-Wno-error=maybe-uninitialized','-Wno-error=uninitialized','-fno-builtin','-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-Wno-unused-local-typedefs','-Werror=lto-type-mismatch']+(['-flto']if lto else[])
    def compile_runtime(label,opt,lto):
        p=O/('native-v33-runtime-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_bytes(runtime.encode());q=subprocess.run(flags(opt,lto)+['-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1000:]+q.stderr[-6000:]);return obj
    def run(label,body,caller,opt,lto,obj):
        p=O/('native-v33-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists()
        rename=lambda body,name,replacement:body.replace(name+'(','__NAME__(',1).replace('__NAME__(',replacement+'(',1)
        body=rename(body,FN,'selected_impl');caller=rename(caller,'func_151674F8','selected_parent');rr=rename(range_body,'func_15168F84','selected_range_impl');aa=rename(after,'func_1510E634','selected_after_impl')
        for name in('selected_impl','selected_parent','selected_range_impl','selected_after_impl'):
            pattern=r'(^[^\n]*\b'+name+r'\()';joined='\n'.join((body,caller,rr,aa));assert re.search(pattern,joined,re.M),name
        text=head+'\n'+body+'\n'+caller+'\n'+rr+'\n'+aa+'\n';text=re.sub(r'^(?=(?:Gfx\s*\*|void\s)selected_(?:impl|parent|range_impl|after_impl)\()', '__attribute__((noinline,noclone)) ',text,flags=re.M)
        p.write_bytes(text.encode());q=subprocess.run(flags(opt,lto)+['-o',str(exe),str(p),str(obj),*fields()],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stdout[-1000:]+q.stderr[-6000:]);warnings=diagnostic(q.stdout+q.stderr,label)
        q=subprocess.run([str(exe)],capture_output=True,timeout=60);info=list(struct.unpack('<6I',q.stderr))if len(q.stderr)==24 else None;assert not q.stdout,(label,q.stdout[:500]);return q.returncode,info,warnings,sha(exe)
    profiles=[]
    for opt in('-O0','-O2','-O3'):
        lto=opt!='-O0';result=run(opt[1:],root,parent,opt,lto,compile_runtime(opt[1:],opt,lto));print(json.dumps(dict(stage='native_profile',profile=opt,exit=result[0],diagnostic=result[1],cases=meta['cases'])),flush=True);assert result[0]==0 and result[1]is None,(opt,result)
        profiles.append(dict(profile=opt,LTO=lto,cases=meta['cases'],exit=result[0],expected_domain_warnings=result[2],binary_SHA256=result[3]))
    obj=compile_runtime('controls','-O2',False);controls={
        'active_gate':('!= 0) {','== 0) {'),
        'matrix_X':(' + 0x114)',' + 0x118)'),
        'matrix_bank_stride':('(D_800BE9C0 << 6)','(D_800BE9C0 << 5)'),
        'resource_cache':('D_800DD1B4 !=','D_800DD1B4 =='),
        'resource_priority':(', 0, 0x3E, 0)',', 0, 0x3F, 0)'),
        'opacity_byte':('[0x122]','[0x124]'),
        'signed_view':(', index);',', (u16)index);'),
        'owner_alpha_rounding':('owner[0x8A] + 255','owner[0x8A] + 0'),
        'scaled_alpha_rounding':('(u32)alpha + 255','(u32)alpha + 0'),
        'primitive_alpha':('0, 0, 0, alpha);','0, 0, 0, alpha ^ 1);'),
        'vertex_count':('0x90), 4, 0);','0x90), 3, 0);'),
        'triangle_order':('gSP1Triangle(g++, 0, 1, 2, 0);','gSP1Triangle(g++, 0, 2, 1, 0);')}
    killed=[]
    for name,(a,b)in controls.items():
        assert a in root,(name,a);result=run('bad-'+name,root.replace(a,b),parent,'-O2',False,obj);assert result[0]!=0,(name,'Control survived');killed.append(dict(name=name,exit=result[0],diagnostic=result[1]));print(json.dumps(killed[-1]),flush=True)
    for name,a,b in [('caller_saved_next','D_800DD198[D_800DD190] = node->next;','D_800DD198[D_800DD190] = NULL;'),('caller_node_lane','draw(output, node, view)','draw(output, (u8 *)node + 4, view)'),('caller_output_cursor','output = draw(output, node, view);','draw(output, node, view);')]:
        assert a in parent,name;result=run('bad-'+name,root,parent.replace(a,b),'-O2',False,obj);assert result[0]!=0,(name,'Control survived');killed.append(dict(name=name,exit=result[0],diagnostic=result[1]));print(json.dumps(killed[-1]),flush=True)
    row=dict(passed=True,vector_metadata=meta,profiles=profiles,two_typed_translation_units=True,actual_root_parent_and_range_C=True,native_after_hook_address_view_independently_MIPS_equivalent=True,exact_before_after_snapshots_at_all4556_events=True,no_hashes_or_retained_byte_masks=True,exact_numeric_guest_data_addresses=True,strict_aliasing_UBSan_O2_O3_LTO_and_fatal_type_mismatch=True,explicit_kind0_or1_active_record_contract=True,expected_alpha_and_stable_mode_home_warnings_recorded=True,effective_C_and_caller_controls=killed,source_SHA256=sha(O/'candidate-v13.c'),vector_SHA256=meta['vector_SHA256'],hardware_FCSR_and_deep_providers_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('profiles','effective_C_and_caller_controls','vector_metadata')}),flush=True)
if __name__=='__main__':main()
