# AZGFD Remote Voltage Monitoring

This project was developed under the Engineering Projects in Community Service (EPICS) program at Arizona State University (ASU).

The system measures voltage and frequency from an Arduino, alerts configured phone numbers when readings leave expected ranges, and includes two browser interfaces for project documentation and logs.

## Repository layout

- `Unchanged Arduino Code` - Arduino sketch for the voltage and frequency sensors. It writes the voltage and frequency values over serial.
- `newMaster.py` - current Raspberry Pi serial monitor and SMS alert script.
- `masterPi.py` - earlier Raspberry Pi serial monitor and SMS alert script.
- `azgfd-main/` - Create React App interface with links to the project spreadsheet and user manual.
- `AZGFD VMWebsite/` - Express and Handlebars interface at `/`, `/logs`, and `/errors`.

## Hardware and runtime

- Arduino board connected to the Raspberry Pi over USB
- Arduino serial baud: `9600`
- Raspberry Pi serial device: `/dev/ttyACM0` by default
- Python dependencies: `pyserial`, `twilio`, `requests`, and `gpiozero`
- Twilio account for SMS alerts

The Arduino sketch reads voltage from `A0` and frequency pulses from pin `2`. It sends one voltage value and one frequency value per second.

## Raspberry Pi monitor

The current script is `newMaster.py`. Install dependencies and configure credentials through environment variables before running it:

```bash
python3 -m pip install pyserial twilio requests gpiozero

export SERIAL_PORT=/dev/ttyACM0
export SERIAL_BAUD_RATE=9600
export TWILIO_ACCOUNT_SID='<Twilio account SID>'
export TWILIO_AUTH_TOKEN='<Twilio auth token>'
export TWILIO_NUMBER='[REDACTED]'
export SMS_RECIPIENTS='+16025551212,+16025550000'

python3 newMaster.py
```

Do not place real credentials in tracked source files or commit a populated `.env` file. Rotate any credentials that were previously stored in source control.

The script waits for the Arduino if `/dev/ttyACM0` is unavailable. It sends no more than one SMS per five-minute cooldown for the configured voltage or frequency condition and exits if the Raspberry Pi CPU temperature exceeds `80 C`.

## React interface

```bash
cd azgfd-main
npm ci
npm start
```

The development server runs at `http://localhost:3000`.

## Express interface

```bash
cd "AZGFD VMWebsite"
npm ci
npm run devStart
```

The server runs on `http://localhost:3000` unless `PORT` is set. The `/logs` and `/errors` routes currently render placeholders; they are not backed by a log database or device API.

## Development

See [DEVELOPMENT.md](DEVELOPMENT.md) for repository structure, commands, and validation guidance.
