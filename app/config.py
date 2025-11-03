import os
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL')
MODEL_PATH = os.getenv('MODEL_PATH', 'app/models/lightgbm_model.joblib')
GEE_CREDENTIALS_PATH = os.getenv('GEE_CREDENTIALS_PATH')
SENTINELHUB_INSTANCE_ID = os.getenv('SENTINELHUB_INSTANCE_ID')
