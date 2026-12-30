import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

try:
    connection = mysql.connector.connect(
        host=os.getenv("TIDB_HOST"),
        port=int(os.getenv("TIDB_PORT", "4000")),
        user=os.getenv("TIDB_USER"),
        password=os.getenv("TIDB_PASSWORD"),
        database=os.getenv("TIDB_DATABASE"),
        ssl_ca=os.path.join(
            os.path.dirname(__file__),
            os.getenv("TIDB_SSL_CA")
        ),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    if connection.is_connected():
        print("VisionGuard AI: TiDB Cloud connected successfully!")

        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        print("TiDB Version:", cursor.fetchone()[0])

        cursor.close()
        connection.close()

        print("TiDB connection test PASSED!")

except Error as e:
    print("TiDB connection error:", e)