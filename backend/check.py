"""Run tests only on a temporary copy of the bundled demo."""
import tempfile,os,shutil,unittest
from pathlib import Path
with tempfile.TemporaryDirectory() as temp:
    root=Path(__file__).resolve().parent
    shutil.copytree(root/'demo',Path(temp)/'copy')
    os.environ['DATA_DIR']=str(Path(temp)/'copy')
    from app.models import engine
    try:
        suite=unittest.defaultTestLoader.loadTestsFromNames(['test_domain','test_ui','test_api'])
        result=unittest.TextTestRunner(verbosity=2).run(suite)
    finally:
        engine.dispose()
    if not result.wasSuccessful():
        raise SystemExit(1)

