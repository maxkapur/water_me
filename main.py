from machine import Pin, ADC
import asyncio
import network

from credentials import ssid, password
import ntptime

logpath = "log.csv"
datapath = "data.csv"

led = Pin("LED", Pin.OUT)
poll_interval_sec = 1200
ntp_interval_sec = 3600


async def main():
    await connect_wifi()

    sync_time_once()
    asyncio.create_task(sync_time())

    moisture_sensor = MoistureSensor("GP26", 43400, 13200)
    col_headers = ",".join(
        [
            "pin",
            "raw_value",
            "scaled_value",
            "year",
            "month",
            "mday",
            "hour",
            "minute",
            "second",
        ]
    )

    try:
        with open(datapath) as f:
            pass
    except OSError:
        write_data(col_headers)
        # Does not exist
        with open(datapath, "w") as f:
            f.write(col_headers + "\n")

    while True:
        print(moisture_sensor.log_moisture())
        await asyncio.sleep(poll_interval_sec)


async def connect_wifi():
    # Seems to need a bit of time
    await asyncio.sleep(2)
    for _ in range(10):
        led.value(1)
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        wlan.connect(ssid, password)

        if wlan.isconnected():
            ip = wlan.ifconfig()[0]
            s = f"Connected on {ip}"
            print(s)
            write_log(s)
            led.value(0)
            return ip

        s = f"Connection failed (status = {wlan.status()}); retrying in 5 seconds"
        print(s)
        write_log(s)
        led.value(0)
        await asyncio.sleep(5)

    s = f"WiFi connection failed; final status = {wlan.status()}"
    print(s)
    write_log(s)
    for _ in range(5):
        await asyncio.sleep(0.1)
        led.toggle()
    led.value(0)
    raise RuntimeError("network connection failed")


def sync_time_once():
    led.value(1)
    ntptime.settime()
    s = f"Updated time to {ntptime.gmtime()}"
    print(s)
    write_log(s)
    led.value(0)


async def sync_time():
    while True:
        await asyncio.sleep(ntp_interval_sec)
        sync_time_once()


def write_log(s):
    led.value(1)
    with open(logpath, "a") as f:
        f.write(s + "\n")
    led.value(0)


def write_data(s):
    led.value(1)
    with open(datapath, "a") as f:
        f.write(s + "\n")
    led.value(0)


class MoistureSensor:
    def __init__(self, pin, calib_dry, calib_wet):
        self.pin = pin
        self.adc = ADC(pin)
        self.calib_dry = calib_dry
        self.calib_wet = calib_wet

    def read_u16(self):
        return self.adc.read_u16()

    def moisture(self, raw_value):
        return (raw_value - self.calib_dry) / (self.calib_wet - self.calib_dry)

    def log_moisture(self):
        raw_value = self.read_u16()
        scaled_value = self.moisture(raw_value)
        year, month, mday, hour, minute, second, *_ = ntptime.gmtime()
        s = f"{self.pin},{raw_value},{scaled_value},{year},{month},{mday},{hour},{minute},{second}"
        write_data(s)
        return s


if __name__ == "__main__":
    asyncio.run(main())
