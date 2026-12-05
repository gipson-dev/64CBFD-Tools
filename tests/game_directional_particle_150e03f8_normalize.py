"""A closed FP-role swap and a bijection on unpassed four-byte private cells."""
from pathlib import Path
import json, struct, sys
from tools.experiments import game_directional_particle_150e03f8_match as p

LABEL='direction-vectors-01'
CELLS={0x54:0x60,0x60:0x68,0x68:0x58,0x58:0x5c,0x5c:0x54}

def normalize(blob,refs):
    raw=list(struct.unpack('>128I',blob));assert raw[0]==0x27bdff70 and raw[-4:]==[0x8fbf004c,0x27bd0090,0x03e00008,0]
    out=raw[:]
    for i,w in enumerate(raw):
        op,rs,rt,fs,fd=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31
        if op in (35,43,49,57) and rs==29 and w&65535 in CELLS:
            out[i]=(w&0xffff0000)|CELLS[w&65535]
        if 34<=i<=63:
            role=lambda r:12 if r==2 else 2 if r==12 else r
            if op==49:out[i]=(out[i]&~0x001f0000)|(role(rt)<<16)
            elif op==17 and rs==16:
                out[i]=(out[i]&~0x001fffc0)|(role(rt)<<16)|(role(fs)<<11)|(role(fd)<<6)
    prov=[dict(source=i,output=i,raw=hex(a),normalized=hex(b),kind='same'if a==b else'private-cell'if a>>26 in(35,43,49,57)and a>>21&31==29 else'closed-FPR-role')for i,(a,b)in enumerate(zip(raw,out))]
    assert sum(a!=b for a,b in zip(raw,out))==16
    return struct.pack('>128I',*out),dict(refs),prov

def main():
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/report['raw_object'],p.FN)
    normal,nrefs,prov=normalize(blob,refs)
    assert (normal,nrefs)==p.payload(p.O/'original-qualified.o',p.FN)
    result=dict(raw_words=128,retail_words=128,frame=144,changed_words=16,insertions=0,omissions=0,
                private_four_byte_cells_raw_to_retail={hex(a):hex(b)for a,b in CELLS.items()},
                closed_FPR2_FPR12_roles_in_words_34_through_63=True,
                all_128_raw_words_and_relocations_transported_once=True,
                all_FP_operation_order_and_operand_order_unchanged=True,provenance=prov,
                source_installed=False,matching_credit=0)
    (p.O/'normalization-recipe.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='provenance'}),flush=True)

if __name__=='__main__':main()
