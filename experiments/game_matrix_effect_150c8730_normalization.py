from tools.experiments import game_matrix_effect_150c8730_packet as target_packet
"""Derive seven allocation guards and compare independent symbolic block effects."""
import csv,hashlib,io,json,struct
from pathlib import Path
from tools.experiments import game_matrix_effect_150c8730_compile as m
O=m.O;R=m.R;B=m.B;FN=m.FN;OWNER='generated_F5800'
def field(w,shift,bits,value):return(w&~(((1<<bits)-1)<<shift))|(value<<shift)
def derive(words):
    w=words[:];assert len(w)==104 and w[0]==0x27bdff40
    assert w[23]==0x8ce30034 and w[29]==0x01e32821
    w[23]=field(w[23],16,5,5)
    w[29]=field(w[29],16,5,5);rs,rt=w[29]>>21&31,w[29]>>16&31;w[29]=field(field(w[29],21,5,rt),16,5,rs)
    assert w[92]==0x460a4002 and w[93]==0x4600040d and w[94]==0x44038000
    w[92]=field(w[92],6,5,16);w[93]=field(field(w[93],11,5,16),6,5,18);w[94]=field(field(w[94],16,5,15),11,5,18)
    for i,old in[(96,0xa4430076),(97,0xa443007a)]:assert w[i]==old;w[i]=field(w[i],16,5,15)
    return w
def plus(a,b):return('add',*sorted((a,b),key=repr))
def block(words,start,end):
    g=[('G',i)for i in range(32)];g[0]=0;f=[('F',i)for i in range(32)];events=[];operations=[]
    for i in range(start,end):
        w=words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fd=w>>6&31;fn=w&63;imm=((w&65535)^32768)-32768
        if op==35:g[rt]=('load32',plus(g[rs],imm));events.append(('R',plus(g[rs],imm),4))
        elif op in(43,41):events.append(('W',plus(g[rs],imm),4 if op==43 else 2,g[rt]if op==43 else('low16',g[rt])))
        elif op==11:g[rt]=('lt.u',g[rs],w&65535)
        elif op==9:g[rt]=plus(g[rs],imm)
        elif op==0 and fn==0:g[rd]=('shl',g[rt],fd)
        elif op==0 and fn==33:g[rd]=plus(g[rs],g[rt])
        elif op==3:pass # delay executes before the typed call argument observation below
        elif op==17 and rs==16 and fn in(1,2,13):
            value=(('mul.s'if fn==2 else'sub.s'),f[rd],f[rt])if fn!=13 else('trunc.w.s',f[rd]);operations.append(value);f[fd]=value
        elif op==17 and rs==0:g[rt]=('bits',f[rd])
        elif w==0:pass
        else:raise AssertionError(('Unexpected symbolic opcode',i,hex(w)))
    return dict(events=events,operations=operations,arguments=[g[4],g[5]]if start==23 else None)
def main():
    target_packet.prepare()
    raw,refs=m.payload(O/'qualified-owner.o',FN);words=m.bound_blob(raw,refs,m.symbol_table);truth=list(struct.unpack('>104I',(O/'original-function.bin').read_bytes()));normalized=derive(words);assert normalized==truth
    for a,z in[(23,30),(92,98)]:assert block(words,a,z)==block(truth,a,z)
    controls=[]
    for label,index,word,a,z in[('wrong-selected-address',29,0x01e62821,23,30),('wrong-FP-operation',92,0x460a4001,92,98),('wrong-angle-store',96,0xa4430078,92,98)]:
        bad=words[:];bad[index]=word;assert block(bad,a,z)!=block(truth,a,z);controls.append(label)
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();assert before.endswith(b'\n')
    oldrows=list(csv.DictReader(io.StringIO(before.decode())));assert not any(x['function']==FN for x in oldrows)
    fields=next(csv.reader(io.StringIO(before.decode())));rows=[]
    for i,(a,b)in enumerate(zip(words,normalized)):
        if a!=b:
            assert 4*i not in refs
            row={k:''for k in fields};row.update(filename=OWNER,function=FN,offset='0x%03X'%(4*i),expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations='-',replacement_relocations='-',note='Normalize attached matrix-effect temporary allocation',omit='false');rows.append(row)
    assert len(rows)==7
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');writer.writerows(rows);suffix=stream.getvalue().encode();(O/'proposed-guards.csv').write_bytes(before+suffix)
    (O/'guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    q=dict(raw_words=104,retail_words=104,frame=192,direct_words=97,guards=7,insertions=0,omissions=0,relocations_unchanged=len(refs),guard_indices=[4*i for i,(a,b)in enumerate(zip(words,normalized))if a!=b],source_SHA256=m.sha(O/'qualified-source.c'),raw_SHA256=m.sha(O/'qualified-owner.o'),old_guard_SHA256=hashlib.sha256(before).hexdigest(),guard_suffix_SHA256=hashlib.sha256(suffix).hexdigest(),guard_prefix_preserved=True,symbolic_blocks_equal=[block(words,23,30),block(words,92,98)],effective_symbolic_controls=controls,roles='V1 to A1 for selected base plus ADDU commutation; F0/F16 to F16/F18 for multiply/truncate; V1 to T7 for converted halfword. Values are defined and consumed within each block; caller-saved live-outs only.',source_installed=target_packet.installed(),matching_credit=0)
    (O/'normalization.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='symbolic_blocks_equal'}),flush=True)
if __name__=='__main__':main()
