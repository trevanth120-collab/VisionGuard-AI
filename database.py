
import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST"),
            user=os.getenv("MYSQL_USER"),
            password=os.getenv("MYSQL_PASSWORD"),
            database=os.getenv("MYSQL_DATABASE"),
            port=int(os.getenv("MYSQL_PORT", "3306"))
        )

        if connection.is_connected():
            return connection

    except Error as e:
        print("MySQL connection error:", e)

    return None


def insert_intrusion_event(track_id, event_type="INTRUSION"):

    connection = get_db_connection()

    if connection is None:
        print("Could not connect to MySQL!")
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO intrusion_events
            (event_date, event_time, tracking_id, event_type)
            VALUES (CURDATE(), CURTIME(), %s, %s)
        """

        values = (track_id, event_type)

        cursor.execute(query, values)
        connection.commit()

        print(
            f"MySQL: Intrusion event saved! Tracking ID: {track_id}"
        )

        return True

    except Error as e:
        print("Error inserting intrusion event:", e)
        return False

    finally:
        if cursor is not None:
            cursor.close()

        connection.close()
