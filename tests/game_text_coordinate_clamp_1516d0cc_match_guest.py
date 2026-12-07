from tools.tests.game_text_coordinate_clamp_1516d0cc_match_guest_core import *
def streams():
    original=tuple(struct.unpack('>133I',(O/'original-target.bin').read_bytes()))
    raw=tuple(bound_blob(*payload(O/'canonical-v32-owner.o','func_1516D0CC'),SYMBOLS))
    normalized=tuple(bound_blob(*payload(O/'selected-v16-generated.o','func_1516D0CC'),SYMBOLS));assert normalized==original
    return original,raw,normalized
def main():qualify(streams(),'guest-v17.json')
if __name__=='__main__':main()
