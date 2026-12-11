import mysql.connector


class Connection:
    def __init__(self, autocommit=True):
        self.__autocommit = autocommit
        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="uas_pbo",
            use_pure=True,
            connection_timeout=5,
            autocommit=autocommit,
        )
        self.cursor = self.conn.cursor()

    def execute(self, query, params=None):
        """Jalankan INSERT/UPDATE/DELETE, mengembalikan id terakhir."""
        self.cursor.execute(query, params or ())
        return self.cursor.lastrowid

    def fetch_all(self, query, params=None):
        self.cursor.execute(query, params or ())
        return self.cursor.fetchall()

    def fetch_one(self, query, params=None):
        self.cursor.execute(query, params or ())
        return self.cursor.fetchone()

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def close(self):
        try:
            self.cursor.close()
            self.conn.close()
        except Exception:
            pass

    # supaya bisa dipakai: with Connection() as db:
    def __enter__(self):
        return self

    def __exit__(self, tipe, nilai, jejak):
        if not self.__autocommit and tipe is not None:
            try:
                self.rollback()
            except Exception:
                pass
        self.close()
