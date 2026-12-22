import serial
import time
from infrastructure.ModuleConfiguration import __RECOVER_USB_PORT

comport: serial.Serial | None = None
comport_name = None

def openComPort(portname):
    global comport
    global comport_name

    comport_name = portname

    if comport is None or not comport.is_open:
        comport = serial.Serial(portname,9600, write_timeout=1)

        print(f'Arduino Channel open on Com Port: {portname}')
        time.sleep(3)  # Give Arduino time to reset after com port is opened.
    else:
        print(f'Arduino Channel is already open - no action was taken.')

def DigitalHigh(pin):
    sendMessage('E', pin, 1, 0)

def DigitalLow(pin):
    sendMessage('E', pin, 0, 0)

def DigitalHighPulse(pin, width):
    sendMessage('P', pin, 1, width)

def DigitalLowPulse(pin, width):
    sendMessage('P', pin, 0, width)

def sendMessage(command, pin, polarity, width):
    message = (ord(command).to_bytes(1, 'big') +
                pin.to_bytes(1, 'big') +
                polarity.to_bytes(1, 'big') +
                width.to_bytes(2, 'big'))
    serialout(message)

def serialout(outbyte):
    global comport

    if comport is None or not comport.is_open:
        raise RuntimeError('Arduino COM port is not open')

    try:
        written = comport.write(outbyte)

        if written != len(outbyte):
            raise serial.SerialTimeoutException(
                f'Only wrote {written} of {len(outbyte)} bytes'
            )


    except (serial.SerialException, OSError) as e:

        print(f'Serial port exception: {type(e).__name__}: {e}')

        if __RECOVER_USB_PORT:
            recovered = _recoverComPort()

            if recovered:
                print('Serial port recovered. Failed command was not repeated.')
            else:
                print('Serial port recovery failed.')
        else:
            print('Serial port recovery disabled.')

        raise

def _recoverComPort():
    global comport

    print("Attempting Arduino COM port recovery")

    # Dispose of the dead Windows handle
    if comport is not None:
        try:
            comport.close()
        except Exception:
            pass

    comport = None
    recovered = False

    # USB controller may need time to re-enumerate
    for _ in range(20):
        try:
            comport = serial.Serial(
                comport_name,
                9600,
                write_timeout=1
            )

            print(f'Arduino COM port recovered on {comport_name}')
            time.sleep(3)

            recovered = True
            break

        except (serial.SerialException, OSError):
            time.sleep(0.5)

    if not recovered:
        comport = None

    return recovered
