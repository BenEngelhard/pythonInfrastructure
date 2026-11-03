import serial
import time

comport: serial.Serial | None = None

def openComPort(portname):
    global comport

    if comport is None or not comport.is_open:
        comport = serial.Serial(portname,9600, write_timeout=1)

        print(f'Arduino Channel open on Com Port: {portname}')
        time.sleep(3)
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

    except Exception as e:
        print(f'Serial port exception: {type(e).__name__}: {e}')

        try:
            comport.close()
        except Exception:
            pass

        comport = None
        print('Serial port crash, restart program')
        raise


