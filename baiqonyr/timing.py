"""Voice turns (start, length in audio/voice.mp3) and where each one starts in the video; writes words.js."""
import os,json
END=35.0
TURNS=[(0,2.479),(2.479,1.141),(3.62,5.176),(8.796,.992),(9.788,5.266),(15.054,1.069),(16.123,4.531),(20.654,2.286),(22.94,3.832),(26.772,2.145),(28.917,2.603)]
GAP={4:.4,6:.35,7:.25,8:.4,9:.4,10:.4}   # short breath before these turns
T=[];o=.2
for i,(a,d) in enumerate(TURNS): o+=GAP.get(i,0);T.append(round(a+o,3))
SC=[0]+[round(T[i]-.15,3) for i in (2,4,6,7,8,9,10)]
open(os.path.dirname(os.path.abspath(__file__))+'/words.js','w').write(f'const END={END},T={json.dumps(T)},SC={json.dumps(SC)};\n')
if __name__=='__main__': print(T,SC)
