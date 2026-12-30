import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

connection = mysql.connector.connect(
    host=os.getenv("TIDB_HOST"),
    port=int(os.getenv("TIDB_PORT", "4000")),
    user=os.getenv("TIDB_USER"),
    password=os.getenv("TIDB_PASSWORD"),
    database="visionguard_ai",
    ssl_ca=os.path.join(
        os.path.dirname(__file__),
        os.getenv("TIDB_SSL_CA")
    ),
    ssl_verify_cert=True,
    ssl_verify_identity=True
)

cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS intrusion_events (
        id INT AUTO_INCREMENT PRIMARY KEY,
        event_date DATE NOT NULL,
        event_time TIME NOT NULL,
        tracking_id INT NOT NULL,
        event_type VARCHAR(50) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

print("Intrusion events table created successfully!")

cursor.close()
connection.close()