from pathlib import Path
import sys,unittest
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'scripts'),str(root/'optimization/analyzers'),str(root/'validators/routing'),str(root/'validators/electrical')]
suite=unittest.TestSuite()
for folder in ('unit','integration','regression'):
    suite.addTests(unittest.TestLoader().discover(str(root/'tests'/folder)))
sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
