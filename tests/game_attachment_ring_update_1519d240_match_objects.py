"""Screen the closed comparison/copy allocation and preserve the complete owner."""
from tools.experiments.game_attachment_ring_update_1519d240_match import *
from collections import Counter
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.alternative_source_draft_word_screen import emit_function
RAW=O/'candidate-v9-owner.o';BASE=O/'baseline-v2-owner.o'
def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;return obj
def main():
    dest=O/'objects-v11.json';assert not dest.exists()
    chosen=json.loads((O/'candidate-v9.json').read_bytes());assert chosen['words']==133 and chosen['frame']==8 and chosen['direct_words']==125
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v11')
    raw,refs=payload(RAW,FN);truth,bindings=payload(original,FN);assert refs==bindings and len(raw)==len(truth)==532
    assert same_functions(BASE,RAW,(FN,))==22 and normalized_pools(BASE)==normalized_pools(RAW)
    words=list(struct.unpack('>133I',raw));want=list(struct.unpack('>133I',truth))
    expected={96:(0x54ef0004,0x55e70004),116:(0x00791021,0x0079c021),117:(0xc4520000,0x8f010000),118:(0xe4920054,0xac810054),119:(0xc4460004,0x8f0f0004),120:(0xe4860058,0xac8f0058),121:(0xc44a0008,0x8f010008),123:(0xe48a005c,0xac81005c)}
    assert {i:(a,b)for i,(a,b)in enumerate(zip(words,want))if a!=b}==expected
    # Same branch destination and delay slot; equality is symmetric.
    assert words[97]==want[97]==0x8099002c and words[122]==want[122]==0x10000006
    assert words[129:]==want[129:]==[0x24020001,0x8fb00004,0x03e00008,0x27bd0008]
    assert all(i*4 not in refs for i in expected)
    # Every copy access has the same width, address, value bits and order.
    transfers=[dict(load_word=117,store_word=118,source_offset=0,destination_offset=84,raw_FPR=18,retail_GPR=1),dict(load_word=119,store_word=120,source_offset=4,destination_offset=88,raw_FPR=6,retail_GPR=15),dict(load_word=121,store_word=123,source_offset=8,destination_offset=92,raw_FPR=10,retail_GPR=1)]
    for row in transfers:
        load,store=row['load_word'],row['store_word'];a,b=words[load],words[store];x,y=want[load],want[store]
        assert a>>26==49 and b>>26==57 and x>>26==35 and y>>26==43
        assert a>>21&31==2 and x>>21&31==24 and b>>21&31==y>>21&31==4
        assert a>>16&31==b>>16&31==row['raw_FPR']and x>>16&31==y>>16&31==row['retail_GPR']
        assert a&65535==x&65535==row['source_offset']and b&65535==y&65535==row['destination_offset']
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();assert old.endswith(b'\n')
    oldrows=list(csv.DictReader(old.decode().splitlines()));assert not any(r['function']==FN for r in oldrows)
    fields=list(oldrows[0]);patches=[]
    for i,(a,b)in expected.items():
        note='Normalize symmetric ring-capacity equality operand order'if i==96 else'Allocate the closed 12-byte float position copy to retail integer registers; preserve all access widths, bits and order'
        patches.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations='-',replacement_relocations='-',note=note,insert_after='',insert_after_relocations='',omit='false'))
    import io
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');writer.writerows(patches)
    ledger=O/'proposed-guards-v11.csv';assert not ledger.exists();ledger.write_bytes(old+stream.getvalue().encode())
    assert list(csv.DictReader(ledger.read_text().splitlines()))[:-8]==oldrows
    def emit(obj,route,guards,overrides=None):
        kwargs=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides or{})
        return pg.emit_padded_assembly(obj,B/'conker/asm/1CA420.s',**kwargs)if route=='generated'else pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**kwargs)
    routes={}
    for route in('generated','generic'):
        oldobj=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv'),'baseline-v11-'+route)
        assert oldobj.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv',{FN:original}),'reference-v11-'+route)
        selected=assemble(emit(RAW,route,ledger),'selected-v11-'+route)
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==payload(original,FN)
        assert same_functions(oldobj,selected,(FN,))==22
        routes[route]=dict(object=selected.name,SHA256=sha(selected))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    links=0
    for i,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={'D_800BE9A4':0x80007ff0+i*0x10000,'D_800BE9E4':0x80018010+i*0x10000}
        outputs={}
        for label,obj in(('original',original),('raw',RAW),('generated',O/routes['generated']['object']),('generic',O/routes['generic']['object'])):
            asm=O/(f'rebase-v11-{i}-{label}.s');mini=asm.with_suffix('.o');elf=asm.with_suffix('.elf');script=asm.with_suffix('.ld')
            text,fs,relocs=parse_object(obj);emitted,unresolved=emit_function(text,fs[FN],relocs,FN,anchors);assert not unresolved;asm.write_text(emitted)
            q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-o',str(mini),str(asm)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            script.write_text('SECTIONS { . = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items())+'\n')
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(mini)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            data=sections(elf)['.text'][1][:532];assert data==struct.pack('>133I',*bound_blob(*payload(obj,FN),anchors));outputs[label]=data;links+=1
        assert outputs['original']==outputs['generated']==outputs['generic']
        fixed=bytearray(outputs['raw'])
        for at,(a,b)in expected.items():assert struct.unpack_from('>I',fixed,at*4)[0]==a;struct.pack_into('>I',fixed,at*4,b)
        assert bytes(fixed)==outputs['original']
    def names(path):
        _,fs,_=parse_object(path);result=[]
        for _,name,row,_ in symbol_rows(path.read_bytes()):
            value=list(row[1:])
            if row[3]&15==4:name='<C-source>'
            if name in fs:value[0]=0;value[1]=0 if name==FN else value[1]
            if name=='.text'and row[3]&15==3:value[:2]=[0,0]
            result.append((name,tuple(value)))
        return Counter(result)
    extra=names(RAW)-names(BASE);missing=names(BASE)-names(RAW)
    assert not missing and extra==Counter({('D_800BE9A4',(0,4,17,0,0)):1}),(extra,missing)
    before_sections,after_sections=sections(BASE),sections(RAW)
    assert set(before_sections)==set(after_sections)
    assert before_sections['.reginfo']==after_sections['.reginfo']and before_sections['.options']==after_sections['.options']
    result=dict(raw_reginfo_options_and_pools_fixed=True,passed=True,function=FN,raw_words=133,retail_words=133,raw_frame=8,retail_frame=8,direct_words=125,guard_rows=8,branch_commutation_words=[96],closed_copy_words=[116,117,118,119,120,121,123],copy_transfers=transfers,no_inserts_omits_or_algorithm_or_call_guards=True,original_unreachable_load_retained_at_word14=True,raw_neighbors_fixed=22,padded_neighbors_fixed=22,all_prior_ledger_bytes_preserved=True,prior_owner_guards=36,whole_owner_routes=routes,GNU_links=links,new_undefined_data='D_800BE9A4 STT_OBJECT',source_installed=False,matching_credit=0,guest_native_FPU_available_copy_projection_and_full_image_still_required=True,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
