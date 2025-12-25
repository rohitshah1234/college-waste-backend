import time
import logging

def background_worker():
    print("Background service started")
    logging.info("Background service started")

    while True:
        # future: camera polling / batch processing
        print("Background check running...")
        logging.info("Background check running...")
        time.sleep(10)  # every 10 seconds