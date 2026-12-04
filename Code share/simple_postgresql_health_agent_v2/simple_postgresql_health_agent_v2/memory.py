import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
load_dotenv()

def connect(prefix):
    return psycopg.connect(host=os.environ[prefix+'_HOST'], port=os.getenv(prefix+'_PORT','5432'), dbname=os.environ[prefix+'_DB'], user=os.environ[prefix+'_USER'], password=os.environ[prefix+'_PASSWORD'], connect_timeout=5, row_factory=dict_row)

def memory(sql, args=(), fetch=True):
    with connect('MEMORY') as c:
        with c.cursor() as cur:
            cur.execute(sql,args)
            return cur.fetchall() if fetch else None

def save(cid, role, content):
    memory('INSERT INTO messages(conversation_id,role,content) VALUES (%s,%s,%s)',(cid,role,content),False)

