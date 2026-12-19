try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
from app.database import initialize,DB
if __name__=='__main__':
    initialize()
    print(DB)
