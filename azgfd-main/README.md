# AZGFD React Interface

This Create React App is the browser navigation interface for the AZGFD Voltage Monitoring project. The project was developed under the Engineering Projects in Community Service (EPICS) program at Arizona State University (ASU).

The page provides links to a Google spreadsheet for data and a Google document for the user manual. It does not collect readings or communicate directly with the Arduino or Raspberry Pi.

## Setup

```bash
npm ci
npm start
```

Open `http://localhost:3000`.

## Commands

- `npm start` - run the development server
- `npm test -- --watchAll=false` - run tests once
- `npm run build` - create a production build
- `npm run eject` - permanently expose CRA configuration; this is not required for normal development

See the repository-level [README](../README.md) and [developer guide](../DEVELOPMENT.md) for the complete system and hardware setup.
