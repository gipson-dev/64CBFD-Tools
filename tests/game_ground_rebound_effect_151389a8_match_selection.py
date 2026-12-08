"""Thirty-row full-owner normalization and closed nonallocated ECOFF audit."""
from tools.experiments.game_ground_rebound_effect_151389a8_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import ast,csv,io
EH=struct.Struct('>16sHHIIIIIHHHHHH');SH=struct.Struct('>10I')
def sections(blob):
    h=EH.unpack_from(blob);rows=[SH.unpack_from(blob,h[6]+i*h[11])for i in range(h[12])];s=rows[h[13]];names=blob[s[4]:s[4]+s[5]]
    out={names[r[0]:].split(b'\0',1)[0].decode():(r,blob[r[4]:r[4]+r[5]]if r[1]!=8 else b'')for r in rows}
    covered=bytearray(len(blob));covered[:EH.size]=b'\1'*EH.size;covered[h[6]:h[6]+h[11]*h[12]]=b'\1'*(h[11]*h[12])
    for r,data in out.values():
        if r[1]in(0,8):continue
        assert len(data)==r[5]and r[4]+r[5]<=len(blob)
        assert not any(covered[r[4]:r[4]+r[5]]),'Overlapping object sections'
        covered[r[4]:r[4]+r[5]]=b'\1'*r[5]
    assert not any(v for i,v in enumerate(blob)if not covered[i]),'Unaccounted nonzero object gap'
    return h,out

def ecoff(blob,row):
    start,size=row[4],row[5];h=struct.unpack_from('>2H23I',blob,start);assert h[0]==0x7009 and h[1]==0x313
    values=h[2:];blocks=[('lines',values[1],values[2],1),('dense',values[3],values[4],8),('procedures',values[5],values[6],52),
      ('symbols',values[7],values[8],12),('options',values[9],values[10],12),('auxiliary',values[11],values[12],4),
      ('local_strings',values[13],values[14],1),('external_strings',values[15],values[16],1),('files',values[17],values[18],72),
      ('relative_files',values[19],values[20],4),('external_symbols',values[21],values[22],16)]
    used=bytearray(size);used[:96]=b'\1'*96;records=[]
    for name,count,offset,unit in blocks:
        if not count:continue
        at=offset-start;n=count*unit;assert 96<=at and at+n<=size,(name,count,offset,start,size)
        assert not any(used[at:at+n]),('Overlapping debug tables',name)
        used[at:at+n]=b'\1'*n;records.append(dict(name=name,count=count,bytes=n))
    data=blob[start:start+size];assert not any(v for i,v in enumerate(data)if not used[i]),'Unaccounted debug padding'
    return dict(structurally_valid_ECOFF=True,tables=records,retained_and_new_member_names={n:data.count(n.encode()+b'\0')for n in('padB4','pad1C','animationFrame','animation','sequence')})

def effects_audit(before,after):
    x=before.read_bytes();y=after.read_bytes();ha,a=sections(x);hb,b=sections(y)
    assert ha[:6]+ha[7:]==hb[:6]+hb[7:] and a.keys()==b.keys()
    changed=[]
    for name,(r,data) in a.items():
        s,new=b[name];assert r[:4]+r[6:]==s[:4]+s[6:]
        if data!=new:changed.append(name)
        if name!='.mdebug':assert r[5]==s[5] and data==new,name
    assert changed==['.mdebug'] and a['.mdebug'][0][2]==b['.mdebug'][0][2]==0
    assert a['.mdebug'][0][1]==b['.mdebug'][0][1]==0x70000005
    assert same_functions(before,after)==1 and normalized_pools(before)==normalized_pools(after)
    return dict(all_file_bytes_and_sections_accounted=True,all_non_debug_payloads_and_properties_identical=True,one_override_function_and_relocations_identical=True,
        nonallocated_ECOFF_only=True,header_geometry_only=True,before=ecoff(x,a['.mdebug'][0]),after=ecoff(y,b['.mdebug'][0]))
def assemble(text,label):
    s=O/(label+'.s');p=O/(label+'.o');assert not s.exists() and not p.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(p),str(s)],cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;return p
def emit(raw,guards,effects,overrides=None):
    objects={'func_15138BC0':effects};objects.update(overrides or {})
    return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,function_objects=objects,word_patches_path=guards,rodata_symbol='jtbl_800A4350_game')
def spec(rows):return ';'.join(kind+':'+name for kind,name in rows) if rows else '-'
def main():
    dest=O/'normalization-v22.json';assert not dest.exists()
    raw=O/'candidate-v12-owner.o';baseline=O/'baseline-v6-owner.o';fx=O/'candidate-v12-effects.o';bfx=O/'baseline-v6-effects.o'
    effectproof=effects_audit(bfx,fx)
    original=assemble((O/'original-target.s').read_text()+'\n.type '+FN+', @function\n.size '+FN+', .-'+FN+'\n','original-v22')
    data,ar=payload(raw,FN);truth,br=payload(original,FN);assert len(data)==len(truth)==536
    assert tuple(bound_blob(truth,br,SYMBOLS))==struct.unpack('>134I',(O/'original-target.bin').read_bytes())
    a,b=struct.unpack('>134I',data),struct.unpack('>134I',truth);head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n');rows=[]
    for i,(v,t) in enumerate(zip(a,b)):
        if v!=t or ar.get(i*4,[])!=br.get(i*4,[]):
            row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(v),replacement=hex(t),expected_relocations=spec(ar.get(i*4,[])),replacement_relocations=spec(br.get(i*4,[])),
                note='Normalize rebound contact callback floating registers and equivalent branch scheduling',insert_after='',insert_after_relocations='',omit='false');writer.writerow(row);rows.append(row)
    assert len(rows)==30
    suffix=O/'guard-suffix-v22.csv';guards=O/'guards-v22.csv';assert not suffix.exists() and not guards.exists();suffix.write_bytes(out.getvalue().encode());guards.write_bytes(head+suffix.read_bytes())
    normalized=assemble(emit(raw,guards,fx),'normalized-v22');substitution=assemble(emit(baseline,B/'conker/retail_word_patches.us.csv',bfx,{FN:original}),'original-substitution-v22')
    assert normalized.read_bytes()==substitution.read_bytes() and payload(normalized,FN)==(truth,br)
    before=B/'conker/build/src/game_161520.c.o';assert same_functions(before,normalized,[FN])==64 and normalized_pools(before)==normalized_pools(normalized)
    assert '.mdebug' not in sections(normalized.read_bytes())[1]
    result=dict(passed=True,private_only=True,raw_words=134,frame=96,direct_words=104,guard_rows=30,insertions=0,omissions=0,
        full_padded_owner_equals_independent_original_substitution=True,other_padded_functions_identical=64,prior_owner_guards=33,pools_identical=True,
        retained_point_effect_override=effectproof,assembled_owner_contains_no_debug_payload=True,complete_prior_guard_prefix_unchanged=True,
        semantic_caller_guest_native_and_adoption_gates_still_pending=True,source_installed=False,matching_credit=0,goal_status='active',
        files={p.name:sha(p) for p in(raw,fx,original,normalized,substitution,guards,suffix)})
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in('files','retained_point_effect_override')}),flush=True)
if __name__=='__main__':main()
