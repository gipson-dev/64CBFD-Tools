"""ABI/source scope, four guarded words, GNU rebases and dispatched faults."""
from tools.tests.game_particle_ring_state_15199a10_match_guest import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import csv,io,re
GUARDS=O/'selected-guards-v11.csv'
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def emit(path,kind,guards):
    opts=dict(filename='generated_1C2C60',word_patches_path=guards)
    return pg.emit_padded_assembly(path,B/'conker/asm/1C2C60.s',**opts)if kind=='generated'else pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**opts)
def main():
    assert not(O/'objects-v19.json').exists();source=(O/'selected-source-v17.c').read_text();old=(B/'conker/src/game/generated_1C2C60.c').read_text()
    vector='typedef struct {\n    f32 x, y, z;\n} KinematicVector;';replacement=source[source.index(vector):source.index('\ns32 func_15199C34')].rstrip();expected=old.replace(vector+'\n\n','').replace('s32 func_15199A10() {\n    return 0;\n}',replacement)
    a=expected.index('// Matched with guarded equality-operand normalization.\ns32 func_1519C910(');b=expected.index('\ns32 func_1519C948(',a);x=source.index('/* Compare the current owner ID with either retained descriptor ID. */\ns32 func_1519C910(');y=source.index('\ns32 func_1519C948(',x)
    expected=expected[:a]+source[x:y]+expected[b:];assert expected==source
    assert 'extern void (*D_8008F8BC[])(PointSoundOwner *);'in source and 's32 func_1519C910(u8 *owner)'in source
    for n in parse_object(O/'selected-raw-v17.o')[1]:
        if n!=FN:assert payload(O/'selected-raw-v17.o',n)==payload(O/'before-v3-owner.o',n),n
    before=list(csv.DictReader(io.StringIO((B/'conker/retail_word_patches.us.csv').read_text())));rows=list(csv.DictReader(io.StringIO(GUARDS.read_text())));assert rows[:len(before)]==before and len(rows)-len(before)==4;indices=[i for i,row in enumerate(rows)if row['filename']=='generated_1C2C60'and row['function']==FN];assert len(indices)==4 and not any(row['function']==FN for row in before)
    controls=[];bound=O/'selected-bound-v12.o';truth=payload(O/'original-v12.o',FN)
    def write_rows(name,data):
        p=O/name;assert not p.exists();s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(data);p.write_text(s.getvalue());return p
    for index in indices:
        changed=[dict(row)for row in rows];changed[index]['expected']=hex(int(changed[index]['expected'],0)^1);wrong=write_rows('guard-v19-wrong-'+str(index)+'.csv',changed)
        changed=[dict(row)for row in rows];changed[index]['expected_relocations']='R_MIPS_HI16:D_800BE9A4';wrong_refs=write_rows('guard-v19-relocations-'+str(index)+'.csv',changed)
        removed=write_rows('guard-v19-removed-'+str(index)+'.csv',[row for i,row in enumerate(rows)if i!=index])
        for kind in('generated','generic'):
            for label,guardfile in(('expected',wrong),('relocations',wrong_refs)):
                try:emit(bound,kind,guardfile)
                except ValueError as error:assert FN in str(error),(label,str(error));controls.append((index,kind,label))
                else:raise AssertionError(('Accepted bad guard',index,kind,label))
            missing=assemble(emit(bound,kind,removed),'guard-v19-removed-'+str(index)+'-'+kind);assert payload(missing,FN)!=truth;controls.append((index,kind,'removal-visible'))
    raw_blob,refs=payload(O/'selected-raw-v17.o',FN);normal=bytearray(raw_blob)
    for index in indices:
        row=rows[index];offset=int(row['offset'],0);assert int.from_bytes(raw_blob[offset:offset+4],'big')==int(row['expected'],0)and not refs.get(offset);normal[offset:offset+4]=int(row['replacement'],0).to_bytes(4,'big')
    routes=[]
    for label,path in(('original',O/'original-v12.o'),('raw',O/'selected-raw-v17.o'),('generated',O/'selected-v12-generated.o'),('generic',O/'selected-v12-generic.o')):
        blob,r=payload(path,FN);routes.append((label,assemble(assembly(blob,r,FN),'rebase-v19-'+label),blob,r))
    routes.append(('normalized',assemble(assembly(bytes(normal),refs,FN),'rebase-v19-normalized'),bytes(normal),refs))
    used={n for _,_,_,r in routes for values in r.values()for _,n in values};assert used=={'D_8008F8C4','D_8008F8BC','D_800BE9A4','func_1519BE1C'}
    for group in range(4):
        entry=ENTRY+group*0x1000000;s={n:SYMBOLS[n]for n in used}
        if group:s={n:(0x11000000 if n.startswith('func_')else 0x81000000)+i*0x10000+(0x7ffc,0x8000,0xfffc)[group-1]for i,n in enumerate(sorted(used))}
        retail=tuple(bound_blob(*truth,s))
        for label,obj,blob,r in routes:
            script=O/f'rebase-v19-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(s.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,data=sections(elf)['.text'];prediction=tuple(bound_blob(blob,r,s));assert address==entry and data[:548]==struct.pack('>137I',*prediction)and data[548:]==bytes(len(data)-548)
            assert sum(x==y for x,y in zip(prediction,retail))==(133 if label=='raw'else 137)
    original,raw,normalized=streams();pairs=0
    for c in(Case(active=0,flags=8),Case(initial=0),Case(tail=1,attachment=0,final=-1),Case(tail=-1),Case(mutation=3,tail=-1),Case(mutation=4,parent=1),Case(alias=1),Case(real=1,parent=1,tail=-1)):
        full=Machine(original,c).run()
        for cut in range(full.all_accesses+1):
            result=[]
            for words in(original,normalized):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==full.all_accesses
                result.append(m)
            a,b=result;assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.trace,a.calls,a.current_pc,a.dispatched_word)==(b.memory,b.r,b.f,b.hi,b.lo,b.condition,b.trace,b.calls,b.current_pc,b.dispatched_word);pairs+=1
    result=dict(passed=True,source_scope='New updater, moved shared vector typedef and one-argument ID-gate cleanup only',target_words=137,frame=56,direct_words=133,guards=4,normalized_words=137,old_guard_rows_preserved=True,guard_controls=len(controls),actual_GNU_links=20,independent_external_bindings=4,signed_HI16_LO16_carries=True,unpatched_raw_differences_honestly_retained=4,normalized_complete_fault_states_equal=True,dispatched_access_cut_pairs=pairs,source_installed=False,matching_credit=0)
    (O/'objects-v19.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
