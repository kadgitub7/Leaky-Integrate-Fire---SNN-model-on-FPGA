"""Write the all-transistor detector and the full chip (electrodes -> amplifier -> detector, on-chip bias) netlists."""
from top9 import *
if __name__=='__main__':
    net=netlist9(False); open(os.path.join(HERE9,'spice','rpeak_detector_v9.spice'),'w').write(net)
    chip=net+'\n'+FE+ref9.ref9()+f'''* ---- full chip: electrodes in, FIRE / REFR / WIN / RS (amplifier in reset) out, 4-bit bias trim (bit low = on, nominal code 8)
.subckt rpeak_chip_v9 inp inn fire refr win rs b0 b1 b2 b3 vdd vss
Xref vb su b0 b1 b2 b3 vdd vss iref9
XMba vb vb vss vss {N} L=20 W=0.42 nf=1
XMbb vb vb vss vss {N} L=20 W=0.42 nf=1
XMbc vb vb vss vss {N} L=20 W=0.42 nf=1
Xfe inp inn ecg por rs vb vdd vss fe9
Xbias vb vref vg vdd vss bias9
Xdet ecg fire refr win vref vg vb vdd vss h p n e e0 ph vth s gate sp arm w ew q rw cz d az rs rpeak_detector_v9
.ends
'''
    open(os.path.join(HERE9,'spice','rpeak_chip_v9.spice'),'w').write(chip)
    n=lambda t,k:len(re.findall(r'^X.*%s'%k,t,re.M)); print('written; device lines:',{k:n(chip,k) for k in ('nfet_01v8','pfet_01v8','cap_mim')},'| A-devices (must be 0):',len(re.findall(r'^A',chip,re.M)))
