import pyodbc
import pandas as pd
from sqlalchemy import create_engine
import urllib

# Check which SQL Server ODBC drivers are installed on your PC
drivers = [d for d in pyodbc.drivers() if 'SQL Server' in d]
print("Available SQL Server Drivers:", drivers)

# Pick the newest available driver automatically
driver = drivers[-1] if drivers else "ODBC Driver 17 for SQL Server"
server = r"Nisaal\SQLEXPRESS"
database = "flipkart_analytics"

params = urllib.parse.quote_plus(
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"Trusted_Connection=yes;"
    f"TrustServerCertificate=yes;"
)

engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

# Quick test query
df_test = pd.read_sql("SELECT TOP 5 product_name, category, discount_price FROM flipkart_other_products", engine)
print("\nConnection Successful!\n")
print(df_test)