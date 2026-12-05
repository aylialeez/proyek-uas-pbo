import mysql.connector

class Connection:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="uas_pbo",
            use_pure=True,
            connection_timeout=5,
            autocommit=True
        )
        self.cursor = self.conn.cursor()
