"""Diagnostico RS485: recibe C=<contador><CR> sin escribir al bus."""
import argparse
import re
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("puerto", help="Puerto del adaptador, por ejemplo COM5")
    args = parser.parse_args()

    try:
        import serial
    except ImportError:
        print("Instala pySerial desde requirements.txt en el venv.", file=sys.stderr)
        return 1

    trama = bytearray()
    descartar = False
    try:
        with serial.Serial(
            args.puerto, baudrate=9600, bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE,
            timeout=2, xonxoff=False, rtscts=False, dsrdtr=False,
        ) as puerto:
            print(f"Puerto {puerto.port}")
            while True:
                datos = puerto.read(puerto.in_waiting or 1)
                if not datos:
                    print("Sin bytes en 2 s.")
                    continue
                for byte in datos:
                    if byte == 0x0D:
                        if not descartar:
                            bruto = bytes(trama) + b"\r"
                            m = re.fullmatch(rb"C=([0-9]{1,10})\r", bruto)
                            if m and int(m[1]) <= 4294967295:
                                detalle = f"Contador: {int(m[1])}"
                            else:
                                detalle = f"Trama inesperada: {bruto!r}"
                            print(f"{detalle} | HEX: {bruto.hex(' ').upper()}")
                        trama.clear()
                        descartar = False
                    elif not descartar:
                        trama.append(byte)
                        if len(trama) >= 80:
                            print(f"Sin CR en 80 bytes | HEX: {trama.hex(' ').upper()}")
                            trama.clear()
                            descartar = True
    except serial.SerialException as exc:
        print(f"Error en {args.puerto}: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nExit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
