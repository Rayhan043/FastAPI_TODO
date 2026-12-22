from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:password@localhost/TodoApplicationDatabase'
SQLALCHEMY_DATABASE_URL = (
    "postgresql+psycopg2://postgres.fygeujurhpuwzzenugij:HDbW2qU4MGttq"
    "@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres")
#SQLALCHEMY_DATABASE_URL = 'mysql+pymysql://root:password@127.0.0.1:3306/todoapplicationdatabase' #For MySql DB

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

Base = declarative_base()

