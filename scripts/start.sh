#!/bin/bash
set -e

exec ./artf-agent --enable-grpc=false --enable-mcp --enable-web --web-port=5000 --health-port=8080 --listen=0.0.0.0
