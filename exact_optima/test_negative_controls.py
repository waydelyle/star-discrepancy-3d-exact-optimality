"""Run each mutant through both production CLI paths including optimized Python."""
import gzip, struct, subprocess, sys
from pathlib import Path
from targets import args

def check(name,data,parameters,accept=False):
    for cmd in (['./verify_cert'],[sys.executable,'-OB','verify_cert.py']):
        r=subprocess.run(cmd+parameters,input=data,capture_output=True)
        ok=(r.returncode==0 and r.stdout.startswith(b'ACCEPT ')) if accept else (
            r.returncode>0 and r.stderr.startswith(b'REJECT ') and b'ACCEPT' not in r.stdout)
        if not ok:
            raise ValueError((name,cmd,r.returncode,r.stdout,r.stderr))
    print('accepted' if accept else 'rejected',name)

valid=gzip.decompress(Path('proofs/N8_sym.bin.gz').read_bytes())
v=args(8,'sym','-')
check('positive reference',valid,v,True)
for i,what in [(0,'magic'),(4,'version'),(5,'N'),(6,'numerator'),(14,'denominator'),(22,'strict'),(23,'symmetry permission')]:
    check(what,valid[:i]+bytes([valid[i]^1])+valid[i+1:],v)
head=valid[:24]
for label,body in [
  ('empty stream',b''),('empty list',b'\0'),('invalid tag',b'\xfd'),('rank zero',b'\1\x08\x08\1'),
  ('rank too high',b'\1\xa8\x08\1'),('zero weight',b'\1\x88\x08\0'),
  ('sense out of range',b'\1\x88\x28\1'),('unrevealed label',b'\1\x78\x08\1'),
  ('negative prefix',b'\xfe\1\x89\x19\1'),('false one-term claim',b'\1\x88\x08\1'),
  ('canonical root cut',b'\xff'),('partial layer cut',b'\xfe\xff'),
  ('incomplete coverage',valid[24:-1]),('suffix',valid[24:]+b'\0')]:
    check(label,head+body,v)
check('wrong external target',valid,['8','1/5','0','1','-'])
check('false retargeted theorem',head[:6]+struct.pack('<QQ',1,5)+valid[22:],['8','1/5','0','1','-'])
check('weak equality used as strict',valid[:22]+b'\1'+valid[23:],['8','3/16','1','1','-'])
check('pruned tree as plain',valid[:23]+b'\0'+valid[24:],args(8,'plain','-'))
check('junk after gzip member',gzip.compress(valid)+b'\0',v)
check('truncated gzip',gzip.compress(valid)[:-1],v)
check('empty file',b'',v)
check('terminal branch',struct.pack('<4sBBQQBB',b'SD3P',1,1,1,2,0,0)+b'\xfe'*4,['1','1/2','0','0','-'])
check('zero closed base',struct.pack('<4sBBQQBB',b'SD3P',1,2,1,2,0,0)+b'\xfe\1\x12\x02\1',['2','1/2','0','0','-'])
one=gzip.decompress(Path('proofs/N1_sym.bin.gz').read_bytes())
params=args(1,'sym','-')
check('algebraic positive',one,params,True)
check('wrong root',one,params[:-1]+['C1,O0'])
