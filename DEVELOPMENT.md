# Developer guide

This project was developed under the Engineering Projects in Community Service (EPICS) program at Arizona State University (ASU).

## Components

### Arduino

`Unchanged Arduino Code` is an Arduino sketch, not a standalone application directory. Open it in the Arduino IDE and upload it to the board used by the monitor. It uses:

- `A0` for the voltage reading
- pin `2` for frequency pulses
- `9600` baud serial communication

The sketch prints a voltage and frequency value in two consecutive serial lines each second.

### Raspberry Pi

`newMaster.py` is the latest monitor script. `masterPi.py` is retained as an earlier implementation.

Both scripts expect the Arduino to remain on `/dev/ttyACM0` by default and communicate at `9600` baud. Their serial port and baud can be overridden in `newMaster.py` through `SERIAL_PORT` and `SERIAL_BAUD_RATE`.

The monitor thresholds are:

- voltage: `110.0` to `130.0`
- frequency: `55.0` to `65.0`
- SMS cooldown: `300` seconds
- Raspberry Pi shutdown temperature: `80 C`

Twilio configuration is read from `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_NUMBER`, and comma-separated `SMS_RECIPIENTS`.

### React interface

The React app in `azgfd-main/` is a navigation screen. It links to Google-hosted spreadsheet and user manual resources and does not call the Raspberry Pi or an API.

```bash
cd azgfd-main
npm ci
npm start
npm test -- --watchAll=false
npm run build
```

### Express interface

The Express app in `AZGFD VMWebsite/` serves Handlebars templates. Its routes are:

- `/` - landing view
- `/logs` - logs view
- `/errors` - errors view

Both `/logs` and `/errors` are template placeholders; no route currently reads device data or writes logs.

```bash
cd "AZGFD VMWebsite"
npm ci
npm run devStart
```

Set `PORT` to change the listening port. `NODE_ENV=development` is selected by `devStart`; `npm start` selects `NODE_ENV=production`.
