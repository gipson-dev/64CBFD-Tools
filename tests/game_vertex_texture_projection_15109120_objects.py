"""Both full owner padders, 185-word transport and independently derived register metadata."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_vertex_texture_projection_15109120_match as p
from tools.tests.game_vertex_texture_projection_15109120_normalize import normalize,original
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools

def assemble(text,label):
    src,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr);return obj

def emit(obj,kind,rules,**extra):
    args=dict(filename=p.OWNER,word_patches_path=rules,**extra)
    if kind=='generic':return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',**args)
    return pg.emit_padded_assembly(obj,p.B/'conker/asm/135D00.s',**args)

def usage(words):
    g=set();f=set()
    for w in words:
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if w==0:continue
        if op==0:
            if fn in(0,3):g.update((rt,rd))
            elif fn==8:g.add(rs)
            elif fn in(33,35,37):g.update((rs,rt,rd))
            else:raise AssertionError(('Unsupported register-use instruction',hex(w)))
        elif op in(4,5,9,33,35,36,41,43):g.update((rs,rt))
        elif op==15:g.add(rt)
        elif op==3:g.add(31)
        elif op in(49,57):g.add(rs);f.add(rt)
        elif op in(53,61):g.add(rs);f.update((rt,rt+1))
        elif op==17:
            if rs in(0,4):g.add(rt);f.add(rd)
            elif rs==16:
                f.add(rd)
                if fn in(0,2,3,60):f.add(rt)
                if fn!=60:f.add(fd)
            elif rs==20 and fn==32:f.update((rd,fd))
            else:assert rs==8
        else:raise AssertionError(('Unsupported register-use opcode',hex(w)))
    return sum(1<<j for j in g if j),sum(1<<j for j in f)

def main():
    proof=json.loads((p.O/'closed-proof-v2.json').read_bytes());assert proof['terminal_segments']==6 and len(proof['effective_controls'])==7
    before,selected=p.O/'before-owner.o',p.O/'selected-owner.o';names=p.parse_object(before)[1];assert len(names)==11 and set(names)==set(p.parse_object(selected)[1])
    assert all(p.payload(before,n)==p.payload(selected,n)for n in names if n!=p.FN)
    pools0,pools1=alloc_pools(before),alloc_pools(selected);assert set(pools0)==set(pools1)and all(pools0[n]==pools1[n]for n in pools0 if n!='.reginfo')
    info0,info1=pools0['.reginfo'],pools1['.reginfo'];assert info0[:4]==info1[:4]and info0[5]==info1[5]==()
    ri0,ri1=struct.unpack('>6I',info0[4]),struct.unpack('>6I',info1[4]);code=struct.unpack('>185I',p.payload(selected,p.FN)[0]);gm,fm=usage(code)
    # IDO also marks three conservative odd companions without explicit uses.
    # Pin that observation separately; do not describe these bits as instructions.
    companions=sum(1<<j for j in(1,3,13));assert all(fm>>(j-1)&1 and not(fm>>j&1)for j in(1,3,13))
    assert ri1==(ri0[0]|gm,ri0[1],ri0[2]|fm|companions,*ri0[3:]),([hex(x)for x in ri0],[hex(x)for x in ri1],hex(gm),hex(fm))
    reginfo=dict(before=[f'{v:08X}'for v in ri0],selected=[f'{v:08X}'for v in ri1],actual_target_GPR_use_mask=f'{gm:08X}',actual_target_FPR_use_mask=f'{fm:08X}',only_added_GPRs=[j for j in range(32)if(ri1[0]&~ri0[0])>>j&1],only_added_FPRs=[j for j in range(32)if(ri1[2]&~ri0[2])>>j&1],decoded_GPR_and_FPR_uses_accounted_for=True,compiler_conservative_odd_companion_bits=[1,3,13],conservative_bits_are_not_explicit_runtime_uses=True,conservative_bits_have_explicit_even_companion_uses=True,all_other_register_metadata_fields_fixed=True,all_other_allocatable_pools_fixed=True)
    blob,refs=p.payload(selected,p.FN);normal,nrefs,prov=normalize(blob,refs);qualified=original();assert(normal,nrefs)==p.payload(qualified,p.FN)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader)
    raw,truth=struct.unpack('>185I',blob),struct.unpack('>185I',normal);rows=[]
    spec=lambda r:';'.join(a+':'+b for a,b in r)if r else'-'
    for j,(a,b)in enumerate(zip(raw,truth)):
        if a==b and refs.get(4*j,[])==nrefs.get(4*j,[]):continue
        row=dict.fromkeys(fields,'');row.update(filename=p.OWNER,function=p.FN,offset=hex(4*j),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=spec(refs.get(4*j,[])),replacement_relocations=spec(nrefs.get(4*j,[])),note='Normalize proved per-view vertex projection schedule and SSA FP allocation',omit='false');rows.append(row)
    assert len(rows)==101 and not any(r['insert_after']for r in rows)
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    for kind in('generic','generated'):
        a=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv'),'before-'+kind);b=assemble(emit(selected,kind,guards),'selected-'+kind);ref=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:qualified}),'original-substitution-'+kind)
        assert b.read_bytes()==ref.read_bytes()and all(p.payload(a,n)==p.payload(b,n)for n in names if n!=p.FN)
        if kind=='generated':assert a.read_bytes()==(p.B/'conker/build/src/game/generated_135D00.c.o').read_bytes()
        reginfo[kind+'_padded_metadata_equal']=alloc_pools(a)==alloc_pools(b)
    (p.O/'reginfo-transition.json').write_text(json.dumps(reginfo,indent=2)+'\n')
    controls=[]
    for label,field,value in(('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_26:func_150A7960')):
        bad=[dict(r)for r in rows];bad[0][field]=value;rules=ledger('negative-'+label+'.csv',bad)
        for kind in('generic','generated'):
            try:emit(selected,kind,rules)
            except ValueError as ex:assert'stale'in str(ex);controls.append([label,kind])
            else:raise AssertionError(('Stale guard accepted',label,kind))
    row=dict(function=p.FN,raw_words=185,retail_body_words=185,layout_slot_words=188,alignment_words=3,frame=264,raw_same_index_words=84,target_guards=101,insertions=0,omissions=0,all_185_raw_words_and_seven_NOPs_have_unique_provenance=True,closed_symbolic_paths=6,whole_raw_and_padded_neighbors_fixed=10,GLOBAL_ASM_definitions_preserved=0,all_raw_allocatable_pools_fixed_except_derived_reginfo=True,raw_reginfo_added_GPRs=reginfo['only_added_GPRs'],raw_reginfo_added_FPRs=reginfo['only_added_FPRs'],raw_reginfo_transition_fully_qualified=True,all_padded_allocatable_pools_and_register_metadata_fixed=reginfo['generic_padded_metadata_equal']and reginfo['generated_padded_metadata_equal'],rodata_symbol_not_forced=True,both_complete_padders_equal_independent_original_substitution=True,effective_stale_controls=controls,relocations=16,ordinary_JALs=4,HI16_LO16_bindings=12,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),old_guard_prefix_bytes=len(old),source_installed=False,matching_credit=0)
    (p.O/'objects-screen-v2.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
