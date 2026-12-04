#!/usr/bin/env bash
cd "$HOME/aiops-lab" || return 1
export LAB_ROOT="$HOME/aiops-lab"
export PATH="$LAB_ROOT/bin:$PATH"
export NO_PROXY="localhost,127.0.0.1"
export no_proxy="$NO_PROXY"
