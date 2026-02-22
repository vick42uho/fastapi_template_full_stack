
import os
import sys

# Add the current directory to sys.path so we can import app
sys.path.append(os.getcwd())

try:
    from app.core.config import settings
    from sqlalchemy import create_engine, text

    print(f"DATABASE URI: {settings.SQLALCHEMY_DATABASE_URI}")

    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
    
    print("Attempting to connect...")
    with engine.connect() as connection:
        print("Connected successfully!")
        
        result = connection.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"))
        tables = [row[0] for row in result]
        print(f"Tables in DB: {tables}")
        
        # Check alembic_version
        try:
            result = connection.execute(text("SELECT * FROM alembic_version;"))
            versions = [row[0] for row in result]
            print(f"Alembic versions: {versions}")
        except Exception as e:
            print(f"Error checking alembic_version: {e}")

except Exception as e:
    print(f"An error occurred: {e}")
