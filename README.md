# water_me

MicroPython script to read values from a Raspberry Pi Pico W moisture sensor and
log them to a CSV.

## Features

- [x] Automatically start recording measurements upon powering on
- [x] Automatically connect to WiFi
- [x] Automatically sync the clock with `ntptime`
- [x] Record measurements to a CSV
- [x] Serve the CSV via HTTP at `/data`

## Installation

To set up the Pi Pico to collect measurements and serve the CSV:

0. Install the
   [Raspberry Pi Pico extension](https://marketplace.visualstudio.com/items?itemName=raspberry-pi.raspberry-pi-pico)
   for VS Code
1. Copy `*.py` to the Pico
2. Copy
   [microdot.py](https://github.com/miguelgrinberg/microdot/blob/286eacd6685b6c58efce606a61cd29efbf7f938d/src/microdot/microdot.py)
   to the Pico
3. Modify `credentials.py` with valid WiFi credentials
4. Place sensor in plant
5. Bob's your uncle

To view a plot of recent measurements in Datasette:

```shell
sudo apt install pipx
PICO_IP='192.168.3.14' ./open_datasette.py http://"$PICO_IP":5000
```
