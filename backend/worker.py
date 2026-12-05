import time
from backend.app import db,operations
from contextlib import contextmanager

def run():
    while True:
        with contextmanager(db)() as c:
            operations.tick(c)
        with contextmanager(db)() as c:
            operations.push(c)
        time.sleep(15)

if __name__=='__main__':run()
