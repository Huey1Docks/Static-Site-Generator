#!/bin/zsh

python3 src/main.py "/huey1docks/"

cd docs && python3 -m http.server 8888


