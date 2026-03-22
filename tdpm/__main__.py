"""Allow running TD-PackMan as: python -m tdpm [project_dir]"""

import sys
from .ui import launch


def main():
    project_dir = sys.argv[1] if len(sys.argv) > 1 else ""
    launch(project_dir)


if __name__ == "__main__":
    main()
