import os, sys
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
GEMINI_EMBEDDING_DIMENSION = int(os.getenv("GEMINI_EMBEDDING_DIMENSION", "768"))

GLOBAL_HL = os.getenv("GLOBAL_HL", "")
GLOBAL_GL = os.getenv("GLOBAL_GL", "")
GLOBAL_LOCATION = os.getenv("GLOBAL_LOCATION", "")

OBJECTIVE = os.getenv("OBJECTIVE", "")
import ast
TASKS_LIST = ast.literal_eval(os.getenv("TASKS_LIST") or "[]")


PINECONE_DB = False
SERP_API = False

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", "")
if PINECONE_API_KEY != "":
    PINECONE_DB = True
    PINECONE_ENVIRONMENT = os.getenv("PINECONE_ENVIRONMENT", "")
    PINECONE_TABLE_NAME = os.getenv("PINECONE_TABLE_NAME", "")

SERP_API_KEY = os.getenv("SERP_API_KEY", "")
if SERP_API_KEY != "":
    SERP_API = True

N_SHOT = int(os.getenv("N_SHOT", "1"))

LOAD_FROM=""

# WARNING, BASI WILL RUN FOREVER IN CONTINUOUS MODE
CONTINUOUS_MODE = False

USER_IN_THE_LOOP = False
