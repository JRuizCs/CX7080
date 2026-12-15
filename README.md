# CX7080 RS-485 Counter Test

This project verifies that a **Beckhoff CX7080 can transmit a counter over RS-485**. 
- CX7080 → USB–RS485 adapter → Windows PC.

<img width="1600" height="960" alt="mcp_generated_1797340420288_0" src="https://github.com/user-attachments/assets/e23d2774-e656-4e91-b0b9-a1c422fc0ff8" />

## Hardware and wiring

You need a **CX7080 running a TwinCAT test project**, a **Windows PC with Python 3**, and a **two-wire USB–RS485 adapter to DB9**.

With the equipment powered off, connect the two signal wires as follows:

| CX7080 X101 DB9 | USB–RS485 adapter |
|---|---|
| **Pin 1 — RS485 (+)** | `D+` / `485+` |
| **Pin 6 — RS485 (−)** | `D−` / `485−` |


## TwinCAT setup

1. Select the RS-485 interface detected by the TwinCAT I/O scan. In the tested setup it appears as **`CCAT DPRAM Slot 0 RS485 (0x10030000)`**. Do not select the RS-232 interface.
2. Set **KL6xx1 Mode (Emulation)**, **64 Data Bytes**, and **9600 baud, 8 data bits, no parity, 1 stop bit (8N1)**. Leave **Extended Ctrl/Status** disabled for this mapping. The 64 bytes specify the process-image data capacity, not the length of each transmitted frame.
3. Call `SerialLineControl` cyclically with `SERIALLINEMODE_PC_COM_PORT` and the `PcComInData` / `PcComOutData` structures. Link the port's `Status` and `Ctrl` to `SerStatus` and `SerCtrl`, respectively. In each direction, map `Data1…Data64` to `D[0]…D[63]`.
4. In the transmitter program, increment the counter about every **500 ms** and pass the frame to `SendString`. Use the same `GVL.TxBuffer` in `SendString` and `SerialLineControl`.

   ```iecst
   sTx := CONCAT(CONCAT('C=', UDINT_TO_STRING(nCounter)), '$R');
   ```

   If `SendString.Busy` is `TRUE`, call it again in the next cycle with the same string. A successful call confirms that the local buffer accepted the frame. The Python output confirms that the frame reached the PC.

<img width="1101" height="596" alt="image" src="https://github.com/user-attachments/assets/2639310d-f282-470f-8595-49a59829d332" />

## Run the receiver on Windows

Open PowerShell in the repository folder, **next to** `leer_rs485.py` and `requirements.txt`. Create the virtual environment and install the dependency. Using the environment's Python executable directly means you do not need to activate `.venv` or change PowerShell's execution policy.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m serial.tools.list_ports -v
```

With the CX7080 in **RUN** and its transmitter program active, start the receiver. Replace `COM5` with the port assigned to your adapter.

```powershell
.\.venv\Scripts\python.exe .\leer_rs485.py COM6
```

Expected output (the script currently uses Spanish console messages):

```text
Contador: 42 | HEX: 43 3D 34 32 0D
Contador: 43 | HEX: 43 3D 34 33 0D
```

Press **Ctrl+C** to stop.

## Troubleshooting

| Symptom | What to check |
|---|---|
| `requirements.txt` not found | Run the command from the folder containing the extracted project files, not from inside `.venv`. |
| `No module named 'serial'` | Install the dependency using the virtual environment's Python. The package is named `pyserial`; the Python import is `serial`. |
| COM port missing or cannot be opened | Check that Windows detects the adapter, use the assigned COM port, and close RealTerm or any other application using it. |
| `Sin bytes en los ultimos 2 s.` | The COM port opened, but no bytes arrived. Check that the CX7080 is running the **transmitter** program, that `nQueued` is increasing, and that the RS-485 output mapping and wiring are correct. |
| `Trama inesperada` | Bytes arrived, but they do not match `C=<counter><CR>`. Check the hex output for `43 3D … 0D` and verify **9600, 8N1** on both sides. |


## Citation

[RS232/RS485 interface — CX7080](https://infosys.beckhoff.com/content/1033/cx7080/10388813323.html)
[Configure RS232/RS485 — CX7080](https://infosys.beckhoff.com/content/1033/cx7080/10396373771.html)
[Serial PC Interface — TwinCAT 3 Serial Communication](https://infosys.beckhoff.com/content/1033/tf6340_tc3_serial_communication/85875723.html)
[Background Communication — TwinCAT 3 Serial Communication](https://infosys.beckhoff.com/content/1033/tf6340_tc3_serial_communication/85871115.html)
[SendString — TwinCAT 3 Serial Communication](https://infosys.beckhoff.com/content/1033/tf6340_tc3_serial_communication/85893643.html)
[venv — Creation of virtual environments](https://docs.python.org/3/library/venv.html)
[pySerial API](https://pyserial.readthedocs.io/en/latest/pyserial_api.html)
