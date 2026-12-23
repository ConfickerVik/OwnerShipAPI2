import os
from dotenv import load_dotenv

load_dotenv()


username = os.getenv("POSTGRES_USER")
password = os.getenv("POSTGRES_PASSWORD")
database = 'rosreestr_data'
host = os.getenv("POSTGRES_HOST")
port = os.getenv("POSTGRES_PORT")

batch_size = 100
