"""Independent actual-Make, Splat definition, full-image and inventory qualification."""
from tools.tests.game_entity_point_scan_150a64c8_match_objects import *
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout

def actual(source_key,source,label,expected):
    previous=owner.SOURCE;owner.SOURCE=source_key;rows=commands(label,True);owner.SOURCE=previous
    assert len(rows)==5;target=C/rows[-1][rows[-1].index('-o')+1]
    swaps={source_key:source.relative_to(C).as_posix(),'retail_layout.us.txt':LAYOUT.relative_to(C).as_posix(),'retail_word_patches.us.csv':(O/'selected-guards-v6.csv').relative_to(C).as_posix()}
    for name in('D3040','13BB20'):swaps['asm/'+name+'.s']=(B/('conker/asm/'+name+'.s')).relative_to(C).as_posix()
    rows=[[swaps.get(x,x)for x in row]for row in rows]
    def shell(row):
        if '>'in row:assert row[-2]=='>';return shlex.join(row[:-2])+' > '+shlex.quote(row[-1])
        return shlex.join(row)
    wrapper=O/(label+'.mk');assert not wrapper.exists();wrapper.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+shell(row)+'\n'for row in rows))
    q=subprocess.run(['make','--no-print-directory','-f',str(wrapper),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:]
    assert target.read_bytes()==expected.read_bytes();(O/(label+'-recipe.json')).write_text(json.dumps(rows,indent=2)+'\n');return target

def definitions():
    import ast
    from types import SimpleNamespace
    tool=R/'tools/n64splat/src';sys.path.insert(0,str(tool))
    from splat.util import symbols,options
    from intervaltree import IntervalTree
    assert Path(symbols.__file__).resolve()==tool/'splat/util/symbols.py'
    declaration='func_150A64C8 = 0x150A64C8; // type:func defined:true\n';old=(B/'conker/symbol_addrs.us.txt').read_bytes();assert b'func_150A64C8'not in old
    proposed=O/'selected-symbol-addrs-v9.txt';assert not proposed.exists();proposed.write_bytes(old+declaration.encode())
    symbols.all_symbols=[];symbols.all_symbols_dict={};symbols.all_symbols_ranges=IntervalTree();symbols.handle_sym_addrs(proposed,[declaration],[])
    assert len(symbols.all_symbols)==1;s=symbols.all_symbols[0];assert(s.name,s.vram_start,s.type,s.defined)==(FN,0x150a64c8,'func',True);s.referenced=True
    symbols.all_symbols.append(symbols.Symbol(0x150a717c,given_name='func_150A717C',type='func',defined=False,referenced=True))
    writer=tool/'splat/scripts/split.py';tree=ast.parse(writer.read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in('write_undefined_auto','write_undefined_funcs_auto')];assert len(nodes)==2
    ns=dict(Path=Path,List=list,symbols=symbols,options=options);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(writer),'exec'),ns)
    out=O/'defined-positive-v9.txt';options.opts=SimpleNamespace(create_undefined_funcs_auto=True,undefined_funcs_auto_path=out);ns['write_undefined_funcs_auto']();assert out.read_text()=='func_150A717C = 0x150A717C;\n'
    s.defined=False;out=O/'undefined-control-v9.txt';options.opts.undefined_funcs_auto_path=out;ns['write_undefined_funcs_auto']();assert out.read_text()=='func_150A64C8 = 0x150A64C8;\nfunc_150A717C = 0x150A717C;\n'
    old=(B/'conker/undefined_funcs_auto.txt').read_bytes();line=b'func_150A64C8 = 0x150A64C8;\n';assert old.count(line)==1
    auto=O/'selected-undefined-funcs-v9.txt';auto.write_bytes(old.replace(line,b''));return auto

def link(objects,label,auto):
    text=(B/'conker/build/conker.ld').read_text()
    for key,obj in objects.items():assert text.count(key)==1;text=text.replace(key,obj.relative_to(C).as_posix())
    script,elf,mapfile=O/(label+'.ld'),O/(label+'.elf'),O/(label+'.map');assert not script.exists()and not elf.exists();script.write_text(text)
    command=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),'-Map',mapfile.relative_to(C).as_posix()]
    command+=['-T'+(auto if n=='undefined_funcs_auto.txt'else B/('conker/'+n)).relative_to(C).as_posix()for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')]
    command+=['--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);(O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:];return elf,mapfile

def predict(before,reference):
    expected=bytearray(before);at=elf_slot_offset(before,0x150a64c8,56);target=(O/'original-target.bin').read_bytes();assert len(target)==56
    assert before[at:at+56]==bytes.fromhex('0000102503e0000800000000')+bytes(44);expected[at:at+56]=target
    hits=[(pos,row)for pos,n,row,_ in symbol_rows(before)if n==FN];assert len(hits)==1;pos,row=hits[0];assert row[1:3]==(0x150a64c8,12)and row[5]==65521
    struct.pack_into('>I',expected,pos+8,56);struct.pack_into('>H',expected,pos+14,5)
    h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52]and len(expected)==len(reference)
    old,new=list(symbol_rows(expected)),list(symbol_rows(reference));assert Counter(token(n,r)for _,n,r,_ in old)==Counter(token(n,r)for _,n,r,_ in new)
    moved=sum(a[1]!=b[1]for a,b in zip(old,new));definitions=defaultdict(deque)
    for _,n,r,_ in old:definitions[token(n,r)].append(r)
    pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
    for pos,n,r,_ in new:
        prior=definitions[token(n,r)].popleft();struct.pack_into('>IIIBBH',expected,pos,r[0],*prior[1:]);encoded=n.encode()+b'\0';start=r[0];assert start+len(encoded)<=len(pool)
        for i,value in enumerate(encoded):assert not covered[start+i]or pool[start+i]==value;pool[start+i]=value;covered[start+i]=1
    assert not any(definitions.values())and all(covered);start=h['.strtab'][4];expected[start:start+len(pool)]=pool
    assert expected==reference,'Full ELF prediction mismatch';return bytes(expected),moved
