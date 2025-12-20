# ultra-meta-seed

A minimal demonstration of a self-monitoring message bus with automatic failover.

## Overview
This project shows a basic event-driven system where:
- A main message bus handles event publishing and subscription
- A guardian component monitors bus health
- If the main bus becomes unresponsive, a backup bus is activated

This is a **simplified educational example** and not intended for production use.

event-driven, message-bus, python, failover, resilience, no-dependencies

## How to Run
```bash

python scripts/demo.py
