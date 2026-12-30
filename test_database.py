
from database import get_db_connection

connection = get_db_connection()

if connection:
    print("Database connection test PASSED!")
    connection.close()
else:
    print("Database connection test FAILED!")
