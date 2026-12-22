# Media MCP

A Python MCP server that lets a local client inspect and prepare permitted video for analysis. It exposes four tools: metadata lookup, MP4 download, JPEG frame extraction and MP3 audio extraction. FFmpeg performs the media processing. The client receives local file paths, not hosted media.

## Run locally on Windows

Install Python 3.11+ and put FFmpeg on PATH. Run Start.bat and connect an MCP client to http://127.0.0.1:8765/mcp using Streamable HTTP.

This prototype is unauthenticated and intended for loopback use only. Do not expose it publicly. Only process video you own or have permission to download and analyse. Media files and runtime state are excluded from this repository.
This public snapshot excludes original media, local outputs, and private project history.

## What was verified

A local MCP client connected and listed the four tools. Using a generated two-second test clip, the client successfully requested three JPEG frames and an MP3. The test did not exercise third-party downloads or a hosted deployment.
