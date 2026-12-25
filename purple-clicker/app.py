import sys

import purple_clicker
import updater
from build_info import VERSION

if __name__ == "__main__":
    print(f"Purple Clicker {VERSION}")
    try:
        if updater.update():
            sys.exit(0)       # the new version has been started
    except Exception as e:
        print(f"Update check failed: {e}")
    try:
        purple_clicker.main()
    except Exception as e:
        print(f"Error: {e}")
        input("Press Enter to close")
