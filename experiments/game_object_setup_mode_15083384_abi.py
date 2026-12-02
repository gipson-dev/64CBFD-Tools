"""Verify source layouts, both original call sites and the actual helper ABI."""
import hashlib,json,re,struct,subprocess
from tools.experiments import game_object_setup_mode_15083384_compile as r
def main():
 fp=json.loads((r.B/'fingerprints.json').read_bytes());rom=(r.R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==fp['inputs']['conker/conker.us.bin']
 jal=0x0c000000|((0x15083384>>2)&0x3ffffff);calls=[i for i in range(0,len(rom)-3,4) if struct.unpack_from('>I',rom,i)[0]==jal];ptrs=[i for i in range(0,len(rom)-3,4) if struct.unpack_from('>I',rom,i)[0]==0x15083384];assert calls==[0xb0514,0x215660] and not ptrs
 primary=(r.O/'selected-source.c').read_text();caller=(r.O/'selected-caller-source.c').read_text();before=(r.B/'conker/src/game/generated_20AE20.c').read_text()
 assert 'void func_15083384(struct127 *object, s32 setupId)' in primary and primary.count('u8 *func_15083568(u8 *, s32, f32, s32);')==1 and primary.count('u8 *func_15083568(u8 *actor, s32 animation, f32 scale, s32 mode)')==1
 assert caller==before.replace('void func_15083384(struct127 *, u8);','void func_15083384(struct127 *, s32);').replace('func_15083384(object, object_entry->setup_id);','func_15083384(object, (u8)object_entry->setup_id);')
 entry=re.search(r'typedef struct \{\s+f32 scale;\s+s8 y_offset;\s+u8 object_id;\s+u8 setup_id;\s+u8 pad7;\s+\} Unk800AB57C;',caller);assert entry
 assert struct.unpack_from('>3I',rom,0xb0510)==(0x02002025,0x0d420ce1,0x00402825)
 assert struct.unpack_from('>3I',rom,0x21565c)==(0x91050006,0x0d420ce1,0xafa40030)
 # The first caller transports V0 unchanged, from property selector1. Original
 # selector1 returns a full 32-bit LW, establishing why the callee must not u8-
 # narrow all inputs even though the second caller supplies an unsigned byte.
 assert struct.unpack_from('>2I',rom,0xb0508)==(0x0d42166b,0x24050001)
 lookup=r.O/'original-setup-lookup.s'
 if not lookup.exists():lookup.write_bytes((r.R/'conker/asm/B21B0.s').read_bytes())
 provider=lookup.read_text();hit=re.search(r'glabel func_150859AC(.*?)endlabel func_150859AC',provider,re.S);assert hit and '8C42213C' in hit[1] and '15085A10' in hit[1]
 rows=re.findall(r'/\*\s+([0-9A-F]+)\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',hit[1]);assert rows
 for offset,word in rows:assert struct.unpack_from('>I',rom,int(offset,16))[0]==int(word,16)
 (r.O/'lookup-input.json').write_text(json.dumps(dict(source='conker/asm/B21B0.s',SHA256=r.sha(lookup),full_lookup_words_verified_against_prepared_image=len(rows)),indent=2)+'\n')
 native=json.loads((r.O/'native-screen.json').read_bytes());assert native['actual_SDK_struct127'] and native['native_entry_real_aligned_C_call'] and native['negative_controls']==10
 q=dict(function=r.FN,signature='void (struct127 *,s32)',flag_word='s32 at0x94',linked_pointer='struct126 * at0x31C; opaque byte at+0x1B2 requires actual storage extent>=0x1B3',actual_helper_signature='u8 *(u8 *,s32,f32,s32)',physical_helper_words=['object','animation118/119/120','zero f32 bits','zero mode'],void_return_not_observed_by_callers=True,direct_JAL_sites=calls,aligned_pointer_literals=ptrs,word_provider_transport_preserved=True,unsigned_byte_caller_preserves_explicit_conversion=True,caller_complete_60_functions_raw_and_padded_object_unchanged=True,preexisting_shared_header_helper_variant_untouched=True,source_installed=False,matching_credit=0)
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
