"""1.8 V -> ~0.88 V switched-capacitor converter for the front end: power stage and clock from classifier_v2/sc.py (class name kept), with a new start-up. Tested in t_conv.py"""
import importlib.util; from fx import *
_s=importlib.util.spec_from_file_location('conv',os.path.join(CL,'sc.py')); conv=importlib.util.module_from_spec(_s); _s.loader.exec_module(conv); CR=float(os.environ.get('CR','6.5'))   # ring capacitor, pF: 6.5 gives 840 Hz at tt
conv.REF=V9   # bias reference from the frozen copy too
def halver2():
    """start-up: a native follower on 3/5 of vin brings the output to 0.8-0.9 V so that the bias reference, and with it the converter's own clock, can start (2/5 of vin left it waiting at 0.52-0.58 V).
    as the reference comes up, its line vb draws 0.1 nA out of the divider: the follower's gate sinks and the follower lets go. No latch, so it takes over again by itself if the reference ever stops."""
    from cells import m,P,N; h=conv.halver(cr=CR,start=False); s=['vin','k1','k2','k3','k4','0']
    K=[m(f'K{i}',s[i+1],s[i+1],s[i],s[i],P,.42,4,4) for i in range(5)]+[f'XK9{i} vin k2 out 0 sky130_fd_pr__nfet_05v0_nvt w=1u l=8u' for i in range(4)]+[m('K10','k2','vb','0','0',N,.42,20,4)]
    return h.replace('.ends halver','\n'.join(K)+'\n.ends halver')
