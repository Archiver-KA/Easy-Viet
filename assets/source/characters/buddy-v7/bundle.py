from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
with ZipFile('Buddy_V7.zip','w',compression=ZIP_DEFLATED,compresslevel=5) as z:
 for f in sorted(Path('out').iterdir()):
  if f.is_file() and f.name not in ['custom.json','trial.json']:z.write(f,'Buddy_V7/'+f.name)
with ZipFile('Buddy_V7.zip') as z:
 print(z.namelist());assert not z.testzip()
