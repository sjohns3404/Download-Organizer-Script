import logging
import shutil
import time
import sys
from pathlib import Path

from watchdog import events
from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

FILE_TYPES = {
    ".pdf": "pdfs",
    ".jar": "jar-files",
    ".zip": "zip-files",
}

class OrganizationHandler(FileSystemEventHandler):
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir

    def on_created(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return

        source = Path(event.src_path)
        f_type = FILE_TYPES.get(source.suffix.lower(), "misc")
        tgt_dir = self.base_dir / f_type
        tgt_dir.mkdir(exist_ok=True)
        target = tgt_dir / source.name
        counter = 1
        while target.exists():
            target = tgt_dir / f"{source.stem}_{counter}{source.suffix}"
            counter += 1
        shutil.move(str(source), str(target))
        logger.info("Moved %s -> %s", source.name, target)

path = "/home/sjohns/Downloads"
base_dir = Path(path).resolve()

event_handler = OrganizationHandler(base_dir)
observer = Observer()
observer.schedule(event_handler, str(base_dir), recursive=False)
observer.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nExited Program")
finally:
    observer.stop()
    observer.join()
