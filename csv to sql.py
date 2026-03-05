import pandas as pd
import sqlite3

csv_file_path = '/Users/eddielaw/PycharmProjects/ams1_api/item-master.csv'
table_name = 'item_master'
database_name = 'item_master.db'

df = pd.read_csv(csv_file_path, encoding='latin1')   # <-- added encoding

conn = sqlite3.connect(database_name)
df.to_sql(table_name, conn, if_exists='replace', index=False)
conn.commit()
conn.close()

print(f"Successfully converted {csv_file_path} to SQL table '{table_name}' in {database_name}")