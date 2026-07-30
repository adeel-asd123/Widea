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


# ---------------------------
# Object Manager
# ---------------------------

class Application(ServiceInterface):

    def __init__(self):
        super().__init__(
            "org.freedesktop.DBus.ObjectManager"
        )


    @method()
    def GetManagedObjects(self):
        return objects



# ---------------------------
# GATT Service
# ---------------------------

class GattService(ServiceInterface):

    def __init__(self, path):

        super().__init__(
            "org.bluez.GattService1"
        )

        self.path = path


    @dbus_property(
        access=PropertyAccess.READ
    )
    def UUID(self) -> "s":
        return SERVICE_UUID


    @dbus_property(
        access=PropertyAccess.READ
    )
    def Primary(self) -> "b":
        return True



# ---------------------------
# Command Notify Characteristic
# ---------------------------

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
    def UUID(self) -> "s":

        return COMMAND_UUID



    @dbus_property(
        access=PropertyAccess.READ
    )
    def Flags(self) -> "as":

        return [
            "read",
            "notify"
        ]



    @method()
    def ReadValue(self, options):

        return self.value



    async def send(self, command):

        self.value = list(
            json.dumps(
                {
                    "command": command
                }
            ).encode()
        )

        print(
            "Command:",
            command
        )

        # Notify would be emitted here after subscription
        # handled by StartNotify in a full implementation



    @method()
    def StartNotify(self):

        print(
            "Notifications enabled"
        )



# ---------------------------
# Response Write Characteristic
# ---------------------------

class ResponseCharacteristic(ServiceInterface):

    def __init__(self, path):

        super().__init__(
            "org.bluez.GattCharacteristic1"
        )

        self.path = path



    @dbus_property(
        access=PropertyAccess.READ
    )
    def UUID(self) -> "s":

        return RESPONSE_UUID



    @dbus_property(
        access=PropertyAccess.READ
    )
    def Flags(self) -> "as":

        return [
            "write"
        ]



    @method()
    def WriteValue(
        self,
        value,
        options
    ):

        print(
            "PC:",
            bytes(value).decode()
        )



# ---------------------------
# Advertisement
# ---------------------------

class Advertisement(ServiceInterface):

    def __init__(self, path):

        super().__init__(
            "org.bluez.LEAdvertisement1"
        )

        self.path = path



    @dbus_property(
        access=PropertyAccess.READ
    )
    def Type(self) -> "s":

        return "peripheral"



    @dbus_property(
        access=PropertyAccess.READ
    )
    def ServiceUUIDs(self) -> "as":

        return [
            SERVICE_UUID
        ]



    @dbus_property(
        access=PropertyAccess.READ
    )
    def LocalName(self) -> "s":

        return "Pi_Command_Server"



    @method()
    def Release(self):

        print(
            "Advertisement released"
        )



# ---------------------------
# Main
# ---------------------------

objects = {}


async def main():

    bus = await MessageBus(
        bus_type="system"
    ).connect()


    app = Application()

    service = GattService(
        "/com/pi/service0"
    )

    command = CommandCharacteristic(
        "/com/pi/service0/command"
    )

    response = ResponseCharacteristic(
        "/com/pi/service0/response"
    )

    advertisement = Advertisement(
        "/com/pi/advertisement"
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
        "/com/pi",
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


    print(
        "BLE server started"
    )


    while True:

        await asyncio.sleep(5)

        await command.send(
            "run_script"
        )


asyncio.run(main())