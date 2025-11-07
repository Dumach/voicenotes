from app.core.config import UPLOAD_DIR, OUTPUT_DIR


def clear_uploads_job():
    print(f"Running job: {clear_uploads_job.__name__} Clearing uploads")
    rmfiles(str(UPLOAD_DIR))
    rmfiles(str(OUTPUT_DIR))


def rmfiles(dir: str):
    import os

    for filename in os.listdir(dir):
        file_path = os.path.join(dir, filename)
        try:
            if os.path.isfile(file_path) and not os.path.islink(file_path):
                os.unlink(file_path)
        except Exception as e:
            print(f"Error deleting {file_path}: {e}")
