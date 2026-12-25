"""
Coco-Guard Launcher
Runs the segregated Coco-Guard Soft UI application.
"""

import os
import sys

base_dir = os.path.dirname(os.path.abspath(__file__))
coco_guard_dir = os.path.join(base_dir, "coco_guard")
if coco_guard_dir not in sys.path:
    sys.path.insert(0, coco_guard_dir)

from app import CocoGuardApp

if __name__ == "__main__":
    app = CocoGuardApp()
    app.mainloop()
