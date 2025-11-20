from db.session import engine, Base
from db.models import *
Base.metadata.create_all(bind=engine)
print("DB OK")
