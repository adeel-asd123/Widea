import asyncio
import json

from dbus_next.aio import MessageBus
from dbus_next.service import (
    ServiceInterface,
    method,
    dbus_property
)

from dbus_next.constants import PropertyAccess


SERVICE_UUID = "12345678-1234-5678-1234-56789abcdef0"
COMMAND_UUID = "12345678-1234-5678-1234-56789abcdef1"
RESPONSE_UUID = "12345678-1234-5678-1234-56789abcdef2"


BLUEZ = "org.bluez"


# -----------------------------
# Base DBus object
# -----------------------------

class Application(ServiceInterface):

    def __init__(self):
        super().__init__(
            "org.freedesktop.DBus.ObjectManager"
        )


    @method()
    def GetManagedObjects(self):
        return objects



# -----------------------------
# GATT Service
# -----------------------------

class Service(ServiceInterface):

    def __init__(self, path, uuid):
        super().__init__(
            "org.bluez.GattService1"
        )

        self.path = path
        self.uuid = uuid


    @dbus_property(
        access=PropertyAccess.READ
    )
    def UUID(self):
        return self.uuid


    @dbus_property(
        access=PropertyAccess.READ
    )
    def Primary(self):
        return True



# -----------------------------
# Characteristics
# -----------------------------

class CommandCharacteristic(ServiceInterface):

    def __init__(self, path):

        super().__init__(
            "org.bluez.GattCharacteristic1"
        )

        self.path = path
        self.value = []



    @dbus_property(
        access=PropertyAccess.READ
    )
    def UUID(self):
        return COMMAND_UUID



    @dbus_property(
        access=PropertyAccess.READ
    )
    def Flags(self):
        return [
            "read",
            "notify"
        ]



    @method()
    def ReadValue(self, options):

        return self.value



    async def notify(self, command):

        data = json.dumps({
            "command": command
        }).encode()

        self.value = list(data)

        print(
            "Sending:",
            command
        )



class ResponseCharacteristic(ServiceInterface):

    def __init__(self, path):

        super().__init__(
            "org.bluez.GattCharacteristic1"
        )



    @dbus_property(
        access=PropertyAccess.READ
    )
    def UUID(self):

        return RESPONSE_UUID



    @dbus_property(
        access=PropertyAccess.READ
    )
    def Flags(self):

        return [
            "write"
        ]



    @method()
    def WriteValue(
        self,
        value,
        options
    ):

        message = bytes(value).decode()

        print(
            "PC replied:",
            message
        )



# -----------------------------
# Advertisement
# -----------------------------

class Advertisement(ServiceInterface):

    def __init__(self, path):

        super().__init__(
            "org.bluez.LEAdvertisement1"
        )

        self.path = path



    @dbus_property(
        access=PropertyAccess.READ
    )
    def Type(self):

        return "peripheral"



    @dbus_property(
        access=PropertyAccess.READ
    )
    def ServiceUUIDs(self):

        return [
            SERVICE_UUID
        ]



    @dbus_property(
        access=PropertyAccess.READ
    )
    def LocalName(self):

        return "Pi_Command_Server"



    @method()
    def Release(self):

        print(
            "Advertisement released"
        )



# -----------------------------
# Main
# -----------------------------

objects = {}


async def main():

    bus = await MessageBus(
        bus_type="system"
    ).connect()


    app = Application()


    service = Service(
        "/com/pi/service0",
        SERVICE_UUID
    )


    command = CommandCharacteristic(
        "/com/pi/service0/char0"
    )


    response = ResponseCharacteristic(
        "/com/pi/service0/char1"
    )


    advertisement = Advertisement(
        "/com/pi/advertisement0"
    )


    objects.update({

        app.path: {
            "org.freedesktop.DBus.ObjectManager": {}
        },

        service.path: {
            "org.bluez.GattService1": {}
        },

        command.path: {
            "org.bluez.GattCharacteristic1": {}
        },

        response.path: {
            "org.bluez.GattCharacteristic1": {}
        }

    })


    bus.export(
        app.path,
        app
    )

    bus.export(
        service.path,
        service
    )

    bus.export(
        command.path,
        command
    )

    bus.export(
        response.path,
        response
    )

    bus.export(
        advertisement.path,
        advertisement
    )


    await bus.request_name(
        "com.pi.bluetooth"
    )


    print(
        "BLE server running"
    )

    print(
        "Advertising as Pi_Command_Server"
    )


    while True:

        await asyncio.sleep(5)

        await command.notify(
            "run_script"
        )


asyncio.run(main())