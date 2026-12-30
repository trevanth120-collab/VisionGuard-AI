
import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_db_connection():
    try:
        required_vars = [
            "TIDB_HOST",
            "TIDB_USER",
            "TIDB_PASSWORD",
        ]

        missing_vars = [
            name for name in required_vars
            if not os.getenv(name)
        ]

        if missing_vars:
            print("Missing database configuration:", missing_vars)
            return None

        ssl_ca = os.getenv("TIDB_SSL_CA")

        connection_options = {
            "host": os.getenv("TIDB_HOST"),
            "port": int(os.getenv("TIDB_PORT", "4000")),
            "user": os.getenv("TIDB_USER"),
            "password": os.getenv("TIDB_PASSWORD"),
            "database": os.getenv("TIDB_DATABASE", "visionguard_ai"),
            "connection_timeout": 15,
        }

        if ssl_ca:
            if not os.path.isabs(ssl_ca):
                ssl_ca = os.path.join(BASE_DIR, ssl_ca)

            connection_options.update({
                "ssl_ca": ssl_ca,
                "ssl_verify_cert": True,
                "ssl_verify_identity": True,
            })

        connection = mysql.connector.connect(**connection_options)

        if connection.is_connected():
            return connection

        connection.close()
        return None

    except (Error, ValueError, OSError) as e:
        print("TiDB connection error:", e)
        return None



def insert_intrusion_event(
    track_id,
    event_type="INTRUSION",
    snapshot_public_id=None
):
    connection = get_db_connection()

    if connection is None:
        print("Could not connect to TiDB Cloud!")
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO intrusion_events
            (event_date, event_time, tracking_id, event_type, snapshot_public_id)
            VALUES (CURDATE(), CURTIME(), %s, %s, %s)
        """

        cursor.execute(
            query,
            (track_id, event_type, snapshot_public_id)
        )

        connection.commit()

        print(
            f"TiDB Cloud: Intrusion event saved! "
            f"Tracking ID: {track_id}"
        )

        return True

    except Error as e:
        print("TiDB insert error:", e)
        return False

    finally:
        if cursor is not None:
            cursor.close()

        connection.close()
