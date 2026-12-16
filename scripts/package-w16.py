"""Package hand-in evidence and the formal movie, leaving editable raw media local."""
from pathlib import Path
import zipfile,json,hashlib
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'submission/W16'
DEST=ROOT/'W16_期末專題_陳彥妤_S11127044.zip'
EXCLUDE={'raw_recordings','audio','rendered','__pycache__'}
def included(p):
    rel=p.relative_to(SRC)
    return not any(x in EXCLUDE for x in rel.parts) and p.name!='W16_夢回NBA_純字幕版.mp4' and p.suffix!='.pyc'
files=[p for p in SRC.rglob('*') if p.is_file() and included(p)]
with zipfile.ZipFile(DEST,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(files):
        z.write(p,'W16/'+p.relative_to(SRC).as_posix())
    for name in ['scripts/build-w16-submission.py','scripts/package-w16.py']:
        z.write(ROOT/name,'W16/reproduce/'+Path(name).name)
    z.writestr('W16/PACKAGE_CONTENTS.txt','正式網站、文件、原始測試證據及正式配音影片納入本包。\n可重編的 raw_recordings、audio、rendered 與純字幕版影片留在原工作區 submission/W16/video，未重複裝入 ZIP。\n網站完整大型模型庫另由原 GitHub Repository 保存。\n')
with zipfile.ZipFile(DEST) as z:
    assert z.testzip() is None
    names=z.namelist()
    if (SRC/'video/video_manifest.json').exists():assert 'W16/video/W16_夢回NBA_期末作品導覽_60秒.mp4' in names
report={'createdAt':datetime.now(timezone.utc).isoformat(),'file':DEST.name,'files':len(names),'bytes':DEST.stat().st_size,'sha256':hashlib.sha256(DEST.read_bytes()).hexdigest(),'crcVerified':True,'formalMovieIncluded':'W16/video/W16_夢回NBA_期末作品導覽_60秒.mp4' in names}
(ROOT/'submission/W16_package_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
