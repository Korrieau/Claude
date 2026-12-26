#!/bin/bash
# usage: supervise.sh NAME CMD...  -- restarts CMD until it exits 0
name=$1; shift
log=/tmp/claude-0/s/861791423991/scratchpad/$name.log
until "$@" >> "$log" 2>&1; do echo "[supervise] $name exited $?, restart in 30s" >> "$log"; sleep 30; done
echo "[supervise] $name finished" >> "$log"
