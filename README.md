# water_me

MicroPython script to read values from a Raspberry Pi Pico W moisture sensor and
log them to a CSV.

Eventually, the goal is to create some sort of webview so I can check on my
plants remotely, but I have analysis paralysis re: how to do that cheaply and
without jabbing holes in my home firewall 😅

## Features

- [x] Automatically start recording measurements upon powering on.
- [x] Automatically connect to WiFi.
- [x] Automatically sync the clock with `ntptime`.
- [x] Record measurements to a CSV.
- [ ] Push measurements over the internet to expose a web interface, perhaps
  using Microdot or GitHub pages or something.

## Installation

0. Install the
   [Raspberry Pi Pico extension](https://marketplace.visualstudio.com/items?itemName=raspberry-pi.raspberry-pi-pico)
   for VS Code
1. Copy `*.py` to the Pico
2. Modify `credentials.py` with valid WiFi credentials.
3. Place sensor in plant
4. Bob's your uncle
