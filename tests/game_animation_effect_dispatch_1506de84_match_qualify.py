from tools.experiments.game_animation_effect_dispatch_1506de84_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'direct-v5-owner.o';BEFORE=O/'baseline-v3-owner.o';ENTRY=0x1506DE84
GUARDS=B/'conker/retail_word_patches.us.csv';TABLE='jtbl_80099D54_game'
def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o')
    assert not src.exists() and not obj.exists()
    src.write_text(text)
    cmd=['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',obj.relative_to(C).as_posix(),src.relative_to(C).as_posix()]
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(body=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],refs={str(at-f['value']):[list(v)for v in rows]for at,rows in rs.items()if f['value']<=at<f['value']+f['size']})for n,f in fs.items()}


def main():
    dest=O/'qualification-v6.json';assert not dest.exists() and json.loads((O/'direct-qualification-v5.json').read_bytes())['passed']
    asm=B/'conker/asm/nonmatchings/game_981E0/func_1506DE84.s'
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+asm.read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    original=assemble(text,'original-v6')
    truth,trefs=payload(original,FN);padded=O/'direct-v5-padded.o'
    assert (truth,trefs)==payload(padded,FN)
    assert bound_blob(truth,trefs,SYMBOLS)==bound_blob(*payload(RAW,FN),{**SYMBOLS,'.rodata':SYMBOLS[TABLE]})
    assert struct.pack('>154I',*bound_blob(truth,trefs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    def emit(obj,override=None,sym=None):return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,rodata_symbol=sym,word_patches_path=GUARDS,function_objects=override)
    ref=assemble(emit(BEFORE,{FN:original}),'reference-v6')
    fit=assemble(emit(RAW,sym=TABLE),'selected-v6')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    assert same_functions(BEFORE,RAW,(FN,))==327
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==327
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v3-padded.o') and normalized_pools(ref)['.rodata'] is None
    old=list(csv.DictReader(GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    row=dict(passed=True,original_substitution_whole_object_equal=True,owner_functions=328,unchanged_neighbors=327,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=0,direct=154,frame=40,exact_original_binding_count=len(trefs),table_replaced_by_retail_binding=True,duplicated_table=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
