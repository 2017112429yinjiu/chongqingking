"""Close the gap between the first enclosed flight and the wall carrying the A04 mailboxes."""
from pathlib import Path
import sys
import bpy
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'acceptance'))
from build import Region,box
def make(out):
    scope=Region('mail-return')
    part=scope.mesh('COL_Unit22_MailWallReturn')
    panels=scope.mesh('Unit22_MailWallDado')
    root='chongqing_district_concrete_wall_006_'
    def plaster(name,tone):
        return scope.pbr(name,tone,root+'diff_2k.jpg',root+'nor_gl_2k.jpg',root+'rough_2k.png',
                         tint=tone,ambient=.07,normal_strength=.17,specular=.18)
    ivory=plaster('aged landing limewash',(.78,.76,.65))
    sage=plaster('sage landing skirting',(.36,.46,.41))
    # ENU. Compartment faces project to Godot Z=18.665. The return stays inside
    # the old jamb depth and outside the marked walking line at Z=19.50.
    def at(e,n,h):return (e,n,16.44+h)
    box(part,at,-55.435,-55.034,-18.374,-18.268,-.030,2.812,ivory)
    box(panels,at,-55.432,-55.036,-18.376,-18.373,.008,1.056,sage)
    scope.save(out)
if __name__=='__main__':make(Path(sys.argv[sys.argv.index('--')+1]).resolve())
