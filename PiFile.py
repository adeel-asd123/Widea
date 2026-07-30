from bluezero import peripheral
import time
import json

COMMAND_UUID = "12345678-1234-5678-1234-56789abcdef1"
RESPONSE_UUID = "12345678-1234-5678-1234-56789abcdef2"

pc_connected = False
response = ""


def on_write(value):
    global response

    data = bytes(value).decode()
    print("PC response:", data)

    response = data


def send_command(command):
    message = json.dumps({
        "command": command
    })

    print("Sending:", message)

    # send notification to PC
    service.characteristics[0].send_notify(
        message.encode()
    )


service = peripheral.Service(
    uuid="12345678-1234-5678-1234-56789abcdef0"
)


characteristic = peripheral.Characteristic(
    uuid=COMMAND_UUID,
    service=service,
    flags=["read", "notify"]
)

response_characteristic = peripheral.Characteristic(
    uuid=RESPONSE_UUID,
    service=service,
    flags=["write"],
    write_callback=on_write
)


service.add_characteristic(characteristic)
service.add_characteristic(response_characteristic)


ble = peripheral.Peripheral(
    name="Pi_Command_Server",
    services=[service]
)


ble.publish()

print("Waiting for PC...")


while True:
    time.sleep(5)

    # Example command
    send_command("run_script")

    time.sleep(10)