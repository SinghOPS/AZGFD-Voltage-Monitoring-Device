import serial, time, os
from twilio.rest import Client
from datetime import datetime
from gpiozero import CPUTemperature

# Message using twilio
account_sid = os.getenv('TWILIO_ACCOUNT_SID')
auth_token = os.getenv('TWILIO_AUTH_TOKEN')

# Twilio phone number and recipient phone number
twilio_number = os.getenv('TWILIO_NUMBER')
recipient_numbers = []

if not account_sid or not auth_token or not twilio_number or not recipient_numbers:
	raise RuntimeError(
		'Set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_NUMBER, '
		'and SMS_RECIPIENTS before starting masterPi.py.'
	)

# Store the mesasges that we want to send
message = 'Hi'

client = Client(account_sid, auth_token)

MAX_VOLTS = 130.0
MIN_VOLTS = 110.0

MAX_FREQ = 65.0
MIN_FREQ = 55.0


consecutiveOB = 5
outOfBoundsV = 0
outOfBoundsF = 0
readError = 0
maxErrors = 4

def getDateTime():
	now = datetime.now()
	dt_string = now.strftime("%m/%d/%Y %H:%M:%S")
	return dt_string


if __name__ == '__main__':
	
	# Arduino connection through USB port 
	while True:
		try:
			ser = serial.Serial(
				os.getenv('SERIAL_PORT', '/dev/ttyACM0'),
				int(os.getenv('SERIAL_BAUD_RATE', '9600')),
				timeout=1
			)
			ser.reset_input_buffer()
			break
			
		# Oops! You forgot to plug in the Arduino
		except serial.serialutil.SerialException:
			print("Please plug in Arduino.")
			time.sleep(3)
		
	while True:
		#try:
		
		# check if the CPU is overheating
		if (CPUTemperature().temperature > 80.0):
			print("System overheating, shutting down.")
			break
		
		# collect measurements from Arduino
		if ser.in_waiting > 0:
			
			startT = time.time()
			#start = datetime.now()

			# Add defaults
			voltage = ser.readline().decode('utf-8', errors='replace').rstrip()
			print(voltage + " Volts")
			
			ser.write(b'FREQ?\n')
			freq = ser.readline().decode('utf-8', errors='replace').rstrip()
			print(freq + " Hz")

			try:
				voltage_value = float(voltage)
				freq_value = float(freq)
			except ValueError:
				print("Invalid serial measurement; skipping this sample.")
				time.sleep(1)
				continue
			
			
			# voltage too high
			if (voltage_value > MAX_VOLTS):
				
				outOfBoundsV += 1
				readError += 1
				
				if outOfBoundsV >= consecutiveOB: 
					dt = getDateTime()
					
					emailContent = "".join(("Voltage critically high: ", voltage, " volts. Measurement taken at ", dt))
					
					message = emailContent

					for recipient_number in recipient_numbers:
						m = client.messages.create(
							to=recipient_number,
							from_=twilio_number,
							body=message
						)
						print('Message sent to', recipient_number, 'with SID:', m.sid, '\n')
					outOfBoundsV = 0
						
			# voltage too low
			elif (voltage_value < MIN_VOLTS):
				
				outOfBoundsV += 1
				readError += 1
	
				if outOfBoundsV >= consecutiveOB: 
					dt = getDateTime()
					
					emailContent = "".join(("Voltage critically low: ", voltage, " volts. Measurement taken at ", dt))

					message = emailContent

					for recipient_number in recipient_numbers:
						m = client.messages.create(
							to=recipient_number,
							from_=twilio_number,
							body=message
						)
						print('Message sent to', recipient_number, 'with SID:', m.sid, '\n')
					
					outOfBoundsV = 0
					
			# Frequency too high
			if (freq_value > MAX_FREQ):
				
				outOfBoundsF += 1
				readError += 1
				
				if outOfBoundsF >= consecutiveOB: 
					dt = getDateTime()
					
					emailContent = "".join(("Frequency critically high: ", freq, " Hz. Measurement taken at ", dt))

					message = emailContent

					for recipient_number in recipient_numbers:
						m = client.messages.create(
							to=recipient_number,
							from_=twilio_number,
							body=message
						)
						print('Message sent to', recipient_number, 'with SID:', m.sid, '\n')
					
					outOfBoundsF = 0
				
			# Frequency too low
			elif (freq_value < MIN_FREQ):
				
				outOfBoundsF += 1
				readError += 1
				
				if outOfBoundsF >= consecutiveOB: 
					dt = getDateTime()
					
					emailContent = "".join(("Frequency critically low: ", freq, " Hz. Measurement taken at ", dt))

					message = emailContent
					for recipient_number in recipient_numbers:
						m = client.messages.create(
							to=recipient_number,
							from_=twilio_number,
							body=message
						)
						print('Message sent to', recipient_number, 'with SID:', m.sid, '\n')
					
					outOfBoundsF = 0
			
			if readError > maxErrors:
				readError = 0
				print("Rebooting")
				os.system("python3 reboot.py")
				client.auth_reset()
				time.sleep(1)
				quit()
			
			time.sleep(1)
			#end = datetime.now()
			endT = time.time()
			print(int(endT-startT), "seconds")
			
			#print(end-start)
