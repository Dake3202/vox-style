"""Voice turns (start, length in audio/voice.mp3) and where each one starts in the video; writes words.js."""
import os,json
END=35.0
TURNS=[(0,3.049),(3.049,.974),(4.023,6.1),(10.123,1.331),(11.454,3.388),(14.842,1.988),(16.83,4.668),(21.498,2.504),(24.002,2.65),(26.652,2.72),(29.372,2.468)]
GAP={4:.35,6:.35,8:.35,9:.35,10:.35}   # short breath before these turns
T=[];o=.2
for i,(a,d) in enumerate(TURNS): o+=GAP.get(i,0);T.append(round(a+o,3))
SC=[0,T[2]-.1]+[round(T[i]-.15,3) for i in (4,6,8,9,10)]
open(os.path.dirname(os.path.abspath(__file__))+'/words.js','w').write(f'const END={END},T={json.dumps(T)},SC={json.dumps(SC)};\n')
if __name__=='__main__': print(T,SC)
