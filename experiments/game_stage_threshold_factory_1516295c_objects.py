"""Derive register-role guards and restore the initialized aggregate read only."""
from tools.experiments import game_stage_threshold_factory_1516295c_match as p
import csv,io,json,shlex,shutil,struct,sys
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
R=p.R;C=p.C;O=p.O;B=p.B;FN=p.FN;OWNER='game_18D770'
def run(args,cwd=C,log=None):
    q=p.subprocess.run([str(a) for a in args],cwd=cwd,capture_output=True,text=True)
    if log:(O/log).write_bytes((q.stdout+q.stderr).encode())
    assert q.returncode==0,(args,q.stdout[-1500:],q.stderr[-2000:]);return q.stdout
def assemble(text,label):
    f=O/(label+'.s');obj=f.with_suffix('.o');f.write_bytes(text.encode());run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',obj,f],R,label+'-as.log');return obj
def assembly(blob,refs):
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+FN+'\n'
    for i,(w,) in enumerate(struct.iter_unpack('>I',blob)):
        text+=f'.word 0x{w:08X}\n'
        for kind,name in refs.get(4*i,[]):text+=f'.reloc .-4,{kind},{name}\n'
    return text+'.size '+FN+',.-'+FN+'\n'
def rename(w,mapping):
    op=w>>26;rs=w>>21&31;fn=w&63
    shifts=[]
    if op in (49,57):shifts=[16]
    elif op==17 and rs==4:shifts=[11]
    elif op==17 and rs==16:
        assert fn in (0,1,3,60),(hex(w),fn)
        shifts=[16,11] if fn==60 else [16,11,6]
    for shift in shifts:
        old=w>>shift&31;w=(w&~(31<<shift))|(mapping.get(old,old)<<shift)
    return w
def actual(selected):
    phase='selected' if selected else 'before';source=O/'selected-source.c' if selected else B/p.SRC;copy=O/('actual-'+phase+'-source.c');copy.write_bytes(source.read_bytes());build=O/('actual-'+phase+'-make');target=build/'src/game_18D770.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    dry=run(['make','--no-print-directory','-f',B/'conker/Makefile','-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()]);commands=[shlex.split(s) for s in dry.replace('\\\n','').splitlines() if s and not s.startswith('rm ')];assert len(commands)==5
    cc=next(c for c in commands if c[0]=='../ido/ido5.3_recomp/cc');assert all(f in cc for f in ('-O2','-g3','-mips2','-o32'))
    guard=O/'selected-guards.csv' if selected else B/'conker/retail_word_patches.us.csv';commands=[[(copy.relative_to(C).as_posix() if v=='src/game_18D770.c' else guard.relative_to(C).as_posix() if v=='retail_word_patches.us.csv' else v) for v in row] for row in commands]
    (O/('actual-'+phase+'-commands.json')).write_bytes((json.dumps(commands,indent=2)+'\n').encode());mk=O/('actual-'+phase+'.mk');mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(v if v=='>' else shlex.quote(v) for v in row)+'\n' for row in commands)).encode());run(['make','--no-print-directory','-f',mk,'all'],log='actual-'+phase+'-Make.log');raw=O/('actual-'+phase+'-raw.o');shutil.copyfile(p.Path(str(target)+'.compact'),raw);return raw,target
def synthetic():
    rows=pc.load_layout(B/'conker/retail_layout.us.txt',OWNER);rom=(R/'conker/conker.us.bin').read_bytes();lines=['/* Complete ROM-derived inventory, not recovered source. */']
    for row in rows:
        lines.append('glabel '+row['name'])
        for va in range(row['address'],row['end'],4):
            at=va-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,at)[0];lines.append(f'/* {at:06X} {va:08X} {w:08X} */ .word 0x{w:08X}')
    f=O/'owner-layout.s';f.write_bytes(('\n'.join(lines)+'\n').encode());return f
def main():
    cp=json.loads((O/'private-checkpoint.json').read_bytes())
    for name,digest in cp['private_artifacts'].items():assert p.sha(O/name)==digest,('Sealed evidence drift',name)
    shutil.copyfile(O/'selected-clean-source.c',O/'selected-source.c');shutil.copyfile(O/'candidate37.o',O/'selected-owner.o')
    raw,refs=p.payload(O/'selected-owner.o',FN);truth,tr=p.payload(O/'original-target.o',FN);assert len(raw)==len(truth)==460 and refs==tr
    words=list(struct.unpack('>115I',raw));original=list(struct.unpack('>115I',truth));assert words[0]==0x27bdff98 and words[61]==0 and words[45]==0xe7ac0048
    maps={'initial':{0:14,2:0,12:16,14:2,16:12},'last_comparison':{4:6,6:8},'reciprocal':{8:10,10:4}};restored=[];rows=[];reasons={}
    for i,w in enumerate(words):
        if i<=60:new=rename(w,maps['initial']);reason='Normalize closed initial threshold FPR allocation'
        elif i==61:new=0xc7a40048;reason='Restore initialized second-threshold local read eliminated by compiler CSE'
        elif i in (63,66):new=rename(w,{12:4});reason='Use the restored local second-threshold FPR value'
        elif 68<=i<=74:new=rename(w,maps['last_comparison']);reason='Normalize closed last-threshold comparison FPR allocation'
        elif 83<=i<=101:new=rename(w,maps['reciprocal']);reason='Normalize closed reciprocal FPR allocation'
        else:new=w;reason='Unchanged'
        restored.append(new)
        if new!=w:
            binding=';'.join(k+':'+n for k,n in refs.get(i*4,[])) or '-'
            rows.append([OWNER,FN,hex(i*4),hex(w),hex(new),binding,binding,reason,'','','false']);reasons[str(i)]=reason
    assert restored==original and len(rows)==23
    # Raw's secondThreshold is stored to the same initialized local slot at45.
    # No writes to that four-byte slot intervene before the restored read at61.
    assert words[45]>>26==57 and words[45]>>16&31==12 and words[45]&65535==72
    assert not any(w>>26 in (40,41,43,57) and w>>21&31==29 and 72<=w&65535<76 for w in words[46:61])
    assert not any(w>>26 in (2,3) for w in words[46:61])
    assert words[63]>>26==17 and words[66]==words[63]
    assert all(words[i]==restored[i] for i,w in enumerate(words) if w>>26 not in (17,49,57) and i!=61)
    proof=dict(function=FN,raw_words=115,retail_words=115,frame=104,raw_C_byte_exact=False,guard_rows=23,insertions=0,omissions=0,non_NOP_source_operations_preserved_under_role_maps=True,all_integer_operations_and_control_flow_unchanged=True,all_original_binding_sites_unchanged=True,FPR_role_maps=maps,restored_read=dict(index=61,word='C7A40048',slot='SP+0x48',initialized_by_raw_index=45,raw_cached_FPR=12,retail_reloaded_FPR=4,no_intervening_slot_write_or_provider=True,ordinary_returning_o32_stack_domain=True),changed_indices=list(map(int,reasons)),reasons=reasons,scope='ABI-observable equivalence under ordinary returning o32 providers; raw access faults/timing and caller-saved FPR reflection excluded. Normalized stream is literal retail.',source_installed=False,matching_credit=0)
    (O/'layout-proof.json').write_bytes((json.dumps(proof,indent=2)+'\n').encode());assemble(assembly(struct.pack('>115I',*restored),tr),'normalized-target')
    buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(rows);add=buf.getvalue();(O/'guard-additions.csv').write_bytes(add.encode());old=(B/'conker/retail_word_patches.us.csv').read_bytes();assert old.endswith(b'\n');(O/'selected-guards.csv').write_bytes(old+add.encode())
    before,oldobj=actual(False);after,newobj=actual(True);assert oldobj.read_bytes()==(B/'conker/build/src/game_18D770.c.o').read_bytes();assert p.payload(after,FN)==(raw,refs);assert p.same_functions(before,after,{FN})==77 and p.normalized_pools(before)==p.normalized_pools(after)
    inventory=synthetic();outputs={}
    for kind,emit in [('generic',lambda obj,g,override=None:pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=g,function_objects=override)),('generated',lambda obj,g,override=None:pg.emit_padded_assembly(obj,inventory,filename=OWNER,word_patches_path=g,function_objects=override))]:
        base=assemble(emit(before,B/'conker/retail_word_patches.us.csv'),'before-'+kind);assert base.read_bytes()==oldobj.read_bytes();selected=assemble(emit(after,O/'selected-guards.csv'),'selected-'+kind);assert selected.read_bytes()==newobj.read_bytes();assert p.payload(selected,FN)==(truth,tr) and p.same_functions(base,selected,{FN})==77 and p.normalized_pools(base)==p.normalized_pools(selected)
        independent=assemble(emit(after,B/'conker/retail_word_patches.us.csv',{FN:O/'original-target.o'}),'original-substitution-'+kind);assert independent.read_bytes()==selected.read_bytes();outputs[kind]=selected
    assert outputs['generic'].read_bytes()==outputs['generated'].read_bytes()
    report=dict(function=FN,words=115,raw_words=115,frame=104,guards=23,replaced_words=23,insertions=0,omissions=0,raw_byte_exact=False,closed_FPR_maps_and_one_initialized_local_reload=True,unchanged_neighbors=77,raw_and_padded_pools_fixed=True,both_complete_padders_equal=True,original_substitution_literal_equal=True,actual_Make_stages=10,compiler_profile_fixed=True,headers_and_Makefile_fixed=True,selected_source_sha256=p.sha(O/'selected-source.c'),selected_raw_object_sha256=p.sha(O/'selected-owner.o'),selected_padded_sha256=p.sha(outputs['generic']),selected_guards_sha256=p.sha(O/'selected-guards.csv'),source_installed=False,matching_credit=0)
    (O/'objects.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
