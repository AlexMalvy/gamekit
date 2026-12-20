import sys

# True when running in the browser through pygbag (Emscripten)
IS_WEB: bool = sys.platform == "emscripten"
