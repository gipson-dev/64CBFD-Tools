"""Qualify the direct constructor and only the callback's private frame/homes."""
from tools.experiments.game_owner_attachment_effect_1519d030_match import *
from collections import Counter
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.alternative_source_draft_word_screen import emit_function

CB='func_1519E464';RAW=O/'candidate-v44-owner.o';BASE=O/'baseline-v2-owner.o'
def assemble(text,label):
    asm,obj=O/(label+'.s'),O/(label+'.o');assert not asm.exists()and not obj.exists();asm.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(asm)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;return obj
def main():
    dest=O/'objects-v34.json';assert not dest.exists();selected=json.loads((O/'candidate-v44.json').read_bytes());assert selected['words']==selected['direct_words']==132 and selected['frame']==200
    asm=(B/'conker/asm/1CA420.s').read_text();fragment='glabel '+CB+'\n'+asm.split('glabel '+CB+'\n',1)[1].split('endlabel '+CB,1)[0]+'endlabel '+CB+'\n'
    (O/'callback-original-v34.s').write_text(fragment)
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n'+fragment+'\n.size '+CB+',.-'+CB+'\n','original-v34')
    assert payload(RAW,FN)==payload(original,FN),'Bound equality must also preserve each literal relocation'
    assert same_functions(BASE,RAW,(FN,CB))==21 and normalized_pools(BASE)==normalized_pools(RAW)
    raw,refs=payload(RAW,CB);truth,bindings=payload(original,CB);assert refs==bindings and len(raw)==len(truth)==268
    words=list(struct.unpack('>67I',raw));want=list(struct.unpack('>67I',truth));patches=[];frames=[];homes=[]
    for i,(a,b)in enumerate(zip(words,want)):
        if a==b:continue
        if i in(0,64):
            assert(a,b)==((0x27bdffc0,0x27bdffc8)if i==0 else(0x27bd0040,0x27bd0038));kind='frame64_to56';frames.append(i)
        elif i in(12,13):
            assert(a,b)==((0x90790004,0x90780004)if i==12 else(0x9098003b,0x9099003b))
            assert words[14]==want[14]==0x13190002
            kind='closed_t8_t9_identity_comparison_allocation'
        else:
            op,rs,rt,imm=a>>26,a>>21&31,a>>16&31,a&65535;assert a&0xffff0000==b&0xffff0000 and rs==29
            if op in(36,40)and rt==8:assert(imm,b&65535)==(0x3f,0x33);kind='retirement_byte_home';homes.append((i,kind))
            else:assert(op,rt,imm,b&65535)in((43,2,0x30,0x2c),(35,7,0x30,0x2c));kind='created_pointer_home';homes.append((i,kind))
        assert i*4 not in refs
        patches.append(dict(filename=OWNER,function=CB,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations='-',replacement_relocations='-',note='Canonical owner-effect callback ABI: qualified private frame, scalar homes and closed identity comparison allocation',insert_after='',insert_after_relocations='',omit='false'))
    assert frames==[0,64]and {kind for _,kind in homes}=={'retirement_byte_home','created_pointer_home'}
    # Reginfo/options, pools, and every other raw definition are protected.
    bs,ns=sections(BASE),sections(RAW);assert set(bs)==set(ns)
    assert {n for n in bs if bs[n]!=ns[n]}<={'.text','.symtab','.strtab','.rel.text','.mdebug','.reginfo','.options'}
    assert bs['.reginfo']==ns['.reginfo']and bs['.options']==ns['.options']
    def symbols(path):
        fs=parse_object(path)[1];out=[]
        for _,name,row,_ in symbol_rows(path.read_bytes()):
            v=list(row[1:]);typ=row[3]&15
            if typ==4:name='<C-source>'
            if name in fs:v[0]=0;v[1]=0 if name==FN else v[1]
            if name=='.text'and typ==3:v[:2]=[0,0]
            out.append((name,tuple(v)))
        return Counter(out)
    extra=symbols(RAW)-symbols(BASE);missing=symbols(BASE)-symbols(RAW);assert not missing and extra==Counter({('D_800A8B80',(0,0,17,0,0)):1,('func_15147A80',(0,0,18,0,0)):1}),(extra,missing)
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();lines=old.splitlines(keepends=True);fields=next(csv.reader([lines[0].decode()]));targets=[]
    for i,line in enumerate(lines[1:],1):
        row=dict(zip(fields,next(csv.reader([line.decode()]))))
        if row['filename']==OWNER and row['function']==CB:targets.append(i)
    assert len(targets)==28
    import io
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');writer.writerows(patches);suffix=stream.getvalue().encode();targetset=set(targets)
    proposed=b''.join(suffix if i==targets[0]else b''if i in targetset else line for i,line in enumerate(lines));guards=O/'proposed-guards-v34.csv';assert not guards.exists();guards.write_bytes(proposed)
    oldrows=list(csv.DictReader(io.StringIO(old.decode())));newrows=list(csv.DictReader(io.StringIO(proposed.decode())));assert[r for r in oldrows if r['function']!=CB]==[r for r in newrows if r['function']!=CB]
    gold=B/('conker/build/'+SOURCE+'.o');routes={}
    def emit(obj,route,ledger,overrides=None):
        kw=dict(filename=OWNER,word_patches_path=ledger,function_objects=overrides or{})
        return pg.emit_padded_assembly(obj,B/'conker/asm/1CA420.s',**kw)if route=='generated'else pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**kw)
    for route in('generated','generic'):
        oldobj=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv'),'baseline-v34-'+route);assert oldobj.read_bytes()==gold.read_bytes()
        reference=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv',{FN:original}),'reference-v34-'+route)
        result=assemble(emit(RAW,route,guards),'selected-v34-'+route);assert result.read_bytes()==reference.read_bytes()
        assert payload(result,FN)==payload(original,FN)and payload(result,CB)==payload(original,CB)and same_functions(oldobj,result,(FN,))==22
        routes[route]=dict(object=result.name,SHA256=sha(result))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    links=0
    for i,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        syms={'D_800A8B80':0x80007ff0+(i%2)*0x10000+(16 if i&2 else 0),'func_1519E304':0x15018000+i*0x10000,'func_15147A80':0x1502fff0+i*0x10000,'memcpy':0x15038010+i*0x10000};linked=[]
        for label,obj in(('original',original),('raw',RAW),('generated',O/routes['generated']['object']),('generic',O/routes['generic']['object'])):
            source=O/(f'rebase-v34-{i}-{label}.s');mini=source.with_suffix('.o');elf=source.with_suffix('.elf');script=source.with_suffix('.ld');text,fs,relocs=parse_object(obj);emitted,unresolved=emit_function(text,fs[FN],relocs,FN,syms);assert not unresolved;source.write_text(emitted);q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-o',str(mini),str(source)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            script.write_text('SECTIONS { . = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in syms.items())+'\n')
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(mini)],capture_output=True,text=True);assert q.returncode==0,q.stderr;actual=sections(elf)['.text'][1][:528];assert len(actual)==528 and actual==struct.pack('>132I',*bound_blob(*payload(obj,FN),syms));linked.append(actual);links+=1
        assert len(set(linked))==1
    result=dict(passed=True,function=FN,all132_words_direct=True,retail_and_raw_frame=200,complete_owner_functions=23,raw_unchanged_neighbors=21,padded_unchanged_neighbors=22,existing_callback_raw_words=67,existing_callback_direct_words=67-len(patches),old_callback_guard_rows=28,new_callback_guard_rows=len(patches),guarded_frame_words=frames,guarded_home_words=homes,all_callback_relocations_and_call_positions_unchanged=True,no_insertions_or_omissions=True,no_algorithm_or_call_instruction_guards=True,closed_comparison_GPR_definitions=[12,13],comparison_branch_and_memory_read_order_unchanged=True,all_other_ledger_rows_byte_preserved=True,unchanged_other_owner_guards=24,new_root_guards=0,raw_new_undefined_symbols=['D_800A8B80','func_15147A80'],raw_reginfo_options_and_pools_fixed=True,root_original_payload_and_relocations_identical=True,whole_owner_routes=routes,GNU_links=links,whole_image_still_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
