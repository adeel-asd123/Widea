import asyncio
import json
import cv2

from bleak import BleakScanner
from bleak import BleakClient

image = cv2.imread('Widea/Widea/fnaf2.png')
cv2.namedWindow("FullScreen Image", cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty("FullScreen Image", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

def run(command):

    print("Command:", command)

    if command == "run_script":
        cv2.imshow("FullScreen Image", image)
        cv2.waitKey(100)
        cv2.destroyAllWindows()
        return "started"

    return "unknown command"

SERVICE_UUID = "12345678-1234-5678-1234-56789abcdef0"

COMMAND_UUID = "12345678-1234-5678-1234-56789abcdef1"

RESPONSE_UUID = "12345678-1234-5678-1234-56789abcdef2"


connected = False


async def notification_handler(client, sender, data):

    try:

        message = json.loads(data.decode())

        result = run(message["command"])

        await client.write_gatt_char(
            RESPONSE_UUID,
            result.encode()
        )

    except Exception as e:
        print(e)


async def connect(device):

    global connected

    print("Connecting...")

    try:

        async with BleakClient(device) as client:

            connected = True

            print("Connected!")

            await client.start_notify(
                COMMAND_UUID,
                lambda s, d:
                asyncio.create_task(
                    notification_handler(
                        client,
                        s,
                        d
                    )
                )
            )

            while client.is_connected:
                await asyncio.sleep(1)

    except Exception as e:

        print("Disconnected:", e)

    connected = False

    print("Waiting for Pi...")


def detection(device, advertisement):

    global connected

    if connected:
        return

    if SERVICE_UUID not in advertisement.service_uuids:
        return

    print("Pi detected!")

    connected = True

    asyncio.create_task(
        connect(device)
    )


async def main():

    scanner = BleakScanner(
        detection_callback=detection
    )

    print("Scanning...")

    await scanner.start()

    while True:
        await asyncio.sleep(1)


asyncio.run(main())