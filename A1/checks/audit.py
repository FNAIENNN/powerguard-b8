"""Run from project using KiCad's bundled Python, after the netlist and DRC have been regenerated."""
from pathlib import Path
from collections import defaultdict, Counter
import math, csv, xml.etree.ElementTree as ET, json, os, hashlib, sys
import pcbnew as p
out=Path(__file__).resolve().parents[1]
name='PowerGuard-A1'
board=out/(name+'.kicad_pcb')
b=p.LoadBoard(str(out/(name+'.kicad_pcb')))
def point(q):return [round(p.ToMM(q.x)-100,6),round(p.ToMM(q.y)-50,6)]
pads=[];lines=[];vias=[]
for f in b.GetFootprints():
 for q in f.Pads():
  if not q.GetNumber():continue
  bo=q.GetBoundingBox()
  pads.append([q.GetNetname(),f.GetReference(),q.GetNumber(),*point(q.GetPosition()),round(p.ToMM(bo.GetWidth()),6),round(p.ToMM(bo.GetHeight()),6),q.GetDrillSize().x])
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):vias.append([t.GetNetname(),*point(t.GetPosition()),p.ToMM(t.GetWidth(p.F_Cu))])
 else:lines.append([t.GetNetname(),t.GetLayerName(),*point(t.GetStart()),*point(t.GetEnd()),p.ToMM(t.GetWidth())])
if '--dump' in sys.argv:json.dump([pads,lines,vias],open('asbuilt.json','w'))
sch=ET.parse(out/'checks/schematic.xml')
pinmap={(q.get('ref'),q.get('pin')):net.get('name') for net in sch.findall('./nets/net') for q in net.findall('./node') if not q.get('ref').startswith('#')}
mapping={(r,i):n for n,r,i,*_ in pads}
assert mapping==pinmap, set(mapping.items())^set(pinmap.items())
assert all(pinmap[(r,i)]==n for n,r,i,*_ in pads)
def check(r,pairs):
 ns=pairs.split()
 for i,x in enumerate(ns,1):
  if x!='-':assert mapping[r,str(i)]==x,(r,i,x,mapping[r,str(i)])
check('R106','V3V3 VIO')
assert {f.GetReference() for f in b.GetFootprints() if f.IsDNP()}=={'R106','U6'}
check('U1','VBP VBN VGN VGP IRP IRN IYN IYP IBP IBN GND GND GND REF AV3 SYNC_N CS_N DRDY_N SCLK MISO MOSI - MCLK CAP GND V3V3 GND GND VRP VRN VYN VYP')
check('U2','GND V3V3 EN BUS_SENSE DC_OK_N MOSI MISO CLK_DRV DRDY_N CS_N SYNC_N - - - - - ALARM LTE_TX LTE_RX KEY STATUS PWR_G PWR_A LINK GEN - BOOT - - - MUTE_N UART_OE - - - RX0 TX0 - - GND GND')
for i,s in enumerate('VR VY VB VG IR IY IB'.split()):
 k=10*(i+1)
 if i<4:check('J'+str(i+1),s+' GND')
 else:
  check('T'+str(i-3),s+' - GND')
  assert b.FindFootprintByReference('R'+str(k)).GetValue()=='10R'
 check('R'+str(k),s+' GND');check('R'+str(k+1),s+' '+s+'P');check('R'+str(k+2),'GND '+s+'N')
 check('C'+str(k),s+'P '+s+'N')
 assert all(z=='F.Cu' for n,z,*_ in lines if n in [s,s+'P',s+'N'])
 assert not any(n in [s,s+'P',s+'N'] for n,*_ in vias)
for r,n in {
 'U3':'FB0 BUS12 BUS12 GND SW0 BST0','U4':'FB1 BUS12 BUS12 GND SW1 BST1',
 'L1':'SW0 V3V8','L2':'SW1 V3V3','R80':'V3V8 FB0','R81':'FB0 GND','R90':'V3V3 FB1','R91':'FB1 GND',
 'C80':'BST0 SW0','C90':'BST1 SW1','Y1':'V3V3 GND OSC V3V3','C4':'CAP GND','C1':'REF GND','C2':'AV3 GND','C3':'V3V3 GND',
 'R4':'OSC MCLK','R5':'CLK_DRV SCLK','J5':'GND TX0 RX0 EN BOOT','J6':'V3V8 GND TO_MODEM FROM_MODEM PKEY GND','U5':'FROM_MODEM GND V3V3 LTE_RX LTE_TX UART_OE VIO TO_MODEM','U6':'V3V3 GND V3V3 - VIO','C100':'V3V3 GND','C101':'VIO GND','C102':'V3V3 GND','C103':'VIO GND','R104':'UART_OE GND','R105':'LTE_TX V3V3','Q1':'KEY_G GND PKEY',
 'J7':'UPS12 GND','J8':'HORN GND','J9':'DC_OK_N GND','Q2':'GATE GND COIL','D4':'BUS12 COIL','D2':'BUS12 FUSED','D3':'BUS12 GND',
 'F1':'UPS12 FUSED','F2':'BUS12 COM12','SW1':'MUTE_N GND','R14':'ALARM GATE','R15':'GATE GND','C11':'V3V8 GND'}.items():check(r,n)
for i,n in [(2,'COIL'),(5,'COM12'),(6,'COM12'),(9,'BUS12'),(10,'HORN')]:assert mapping['K1',str(i)]==n
for r,i in [('U1','22'),('K1','1')]:assert mapping[r,i].startswith('unconnected-')
pt=defaultdict(list);turns=Counter();issues=[];lengths=Counter()
def contact(n,l,x,y):
 return any(nn==n and (l=='F.Cu' or dr) and abs(x-a)<w/2 and abs(y-b)<h/2 for nn,r,i,a,b,w,h,dr in pads)
for j,(n,l,x,y,u,v,w) in enumerate(lines):
 dx=round(u-x,5);dy=round(v-y,5)
 assert (dx or dy) and (abs(dx)==abs(dy) or dx==0 or dy==0)
 a=round(math.degrees(math.atan2(dy,dx)))%360
 pt[n,l,x,y].append(a);pt[n,l,u,v].append((a+180)%360)
 lengths[n]+=math.hypot(dx,dy)
 for nn,ll,e,f,g,h,ww in lines[:j]:
  if nn!=n or ll!=l:continue
  ux=g-e;uy=h-f;den=dx*uy-dy*ux
  if abs(den)<1e-6:
   if abs((e-x)*dy-(f-y)*dx)>1e-6:continue
   if max(min(x,u),min(e,g))<min(max(x,u),max(e,g)) or max(min(y,v),min(f,h))<min(max(y,v),max(f,h)):issues.append(('overlap',n,l,x,y,e,f))
  else:
   t=((e-x)*uy-(f-y)*ux)/den;s=((e-x)*dy-(f-y)*dx)/den
   if 1e-5<t<.99999 and 1e-5<s<.99999 and not contact(n,l,x+t*dx,y+t*dy):issues.append(('crossover',n,x,y))
for (n,l,x,y),ang in pt.items():
 if contact(n,l,x,y):turns['pad']+=1;continue
 if len(ang)==1:
  assert any(n==k and a==x and b==y for k,a,b,w in vias),(n,l,x,y)
  turns['via end']+=1
 elif len(ang)==2:
  a=abs(ang[1]-ang[0]);a=180-min(a,360-a);turns[a]+=1
  if a>45:issues.append(('bend',n,x,y,a))
 else:turns['branch']+=1
for n,x,y,_ in vias:
 if n!='GND':assert any((n,l,x,y) in pt for l in ['F.Cu','B.Cu'])
for n,l,x,y,u,v,w in lines:assert not n.startswith('unconnected-')
with open(out/'checks/net-audit.csv','w',newline='') as z:
 c=csv.writer(z);c.writerow(['Net','Schematic and board pins','Tracks','Length mm excluding pours','Vias'])
 for n in sorted(set(mapping.values())):c.writerow([n,' '.join(sorted(r+'.'+i for (r,i),s in mapping.items() if s==n)),sum(j[0]==n for j in lines),round(lengths[n],2),sum(j[0]==n for j in vias)])
s=f'''PowerGuard A1   |   Independent checks on the saved KiCad board
Board SHA256  {hashlib.sha256(board.read_bytes()).hexdigest()}

Schematic netlist to PCB correspondence    {len(pinmap)} distinct reference / pin pairs checked
Numbered copper pads checked              {len(pads)} including repeated pads
Active nets                              {sum(not s.startswith('unconnected-') for s in set(mapping.values()))}
Intentional no-connect nets                {sum(s.startswith('unconnected-') for s in set(mapping.values()))}
Segments checked                          {len(lines)}
Vias                                      {len(vias)} including {sum(n=='GND' for n,*_ in vias)} GND stitches
Off-axis track segments                   0
45 degree changes of direction             {turns[45]}
90 degree inline bends                     {turns[90]}
Branches outside pads                      {turns['branch']}
Collinear overlaps and crossovers          {len(issues)} issues total
All seven sensor inputs and RC pairs       Front copper, zero signal vias

Checks use the actual KiCad PCB, its separately exported XML netlist and pin expectations for the ADC, CPU, clock, filters, switches, modem, relay and converters.
The angle test examines same-layer, two-segment bends outside pad copper. Branches, pad entries and layer changes are separate. Pours are verified by KiCad DRC.
Connectivity cannot verify thermal limits, noise, protection, isolation, firmware, audio or measured accuracy.
'''
print(issues[:10]);assert not issues
(out/'checks/route-audit.txt').write_text(s);print(s[:870])
