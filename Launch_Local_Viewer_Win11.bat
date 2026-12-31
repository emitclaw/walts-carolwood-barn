@echo off
title Walt's Carolwood Barn - Local 3D Comparison Viewer (v6.3 to v8.0 HO 1:87.1)
cd /d "%~dp0"
echo Starting local HTTP server for Walt's Carolwood Barn Interactive 3D Comparison Viewer...
echo Opening http://127.0.0.1:8766/index.html in your default Windows 11 browser...
start "" "http://127.0.0.1:8766/index.html"
python -m http.server 8766 --bind 127.0.0.1
