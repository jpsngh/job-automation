from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
for name in ('private','results','drafts'):(root/name).mkdir(exist_ok=True)
for name in ('profile.json','form-answers.md','cv.md'):
 dest=root/'private'/name
 if not dest.exists():shutil.copyfile(root/(Path(name).stem+'.example'+Path(name).suffix),dest)
for name in ('applications.csv','application-history.csv'):
 path=root/'results'/name
 if not path.exists():path.write_text('Timestamp,Employer,Role,ID,URL,Status,Reference,Reason\n',encoding='utf8')

