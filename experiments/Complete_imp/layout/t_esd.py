"""pad protection on the electrode inputs (issue O14): one diode to ground and one to 1.8 V, 200 um2 each (sizes proposed). Leakage and capacitance of the pair at the pad, then the voltage that this leakage makes on the electrode. The amplifier input itself is a MIM capacitor, no gate or junction is connected to the pad. usage: t_esd.py"""
import sys,os,re; sys.path.insert(0,'../classifier_v2'); import sp,subprocess
P=sp.PDK+'/cells'; NG='C:/Spice64/bin/ngspice_con.exe'
for co in('tt','ff'):
    for tt in(37,45,60):
        f=os.environ['TEMP'].replace('\\','/')+f'/clf2/esd_{co}{tt}.spice'; open(f,'w').write(f'''* esd
{chr(10).join('.param sky130_fd_pr__'+a+'__'+b+'junction_mult=1' for a in ('nfet_01v8','pfet_01v8') for b in 'ap')}
{sp.lib(co)}
.include "{P}/diode_pw2nd_05v5/sky130_fd_pr__diode_pw2nd_05v5.model.spice"
.include "{P}/diode_pd2nw_05v5/sky130_fd_pr__diode_pd2nw_05v5.model.spice"
Vp pad 0 dc 0.3 ac 1
Vd vdda 0 1.98
D1 0 pad sky130_fd_pr__diode_pw2nd_05v5 area=200 pj=60
D2 pad vdda sky130_fd_pr__diode_pd2nw_05v5 area=200 pj=60
.option gmin=1e-20 abstol=1e-20 reltol=1e-6
.temp {tt}
.control
dc Vp 0.15 0.45 0.15
print i(Vp)
ac lin 1 10 10
print mag(i(Vp))/62.83
quit
.endc
.end
'''); r=subprocess.run([NG,'-b',f],capture_output=True,text=True,timeout=100); o=r.stdout+r.stderr; print(co,tt,'C |',[l.split()[1:] for l in o.split('\n') if re.match(r'\d+\s',l)],[l for l in o.split('\n') if 'mag' in l or 'rror' in l][:3])
