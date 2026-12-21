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
		'and SMS_RECIPIENTS before starting newMaster.py.'
	)

client = Client(account_sid, auth_token)

voltage = 0.0
freq = 15.0

MAX_VOLTS = 130.0
MIN_VOLTS = 110.0

MAX_FREQ = 65.0
MIN_FREQ = 55.0

textSent = False
textInterval = 300.0
textSendTime = 0
currentTime = 0

#readError = 0
#maxErrors = 6

def getDateTime():
	now = datetime.now()
	dt_string = now.strftime("%m/%d/%Y %H:%M:%S")
	return dt_string
	
#dt = getDateTime()
message = ""
#("Voltage critically high: " + voltage + " volts. Measurement taken at " + dt)


if __name__ == '__main__':
	print("Reading from Arduino")
	time.sleep(3)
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
		
	print("Successfully connected with arduino")
	while True:
		# check if the CPU is overheating
		if (CPUTemperature().temperature > 80.0):
			print("System overheating, shutting down.")
			dt = getDateTime()
			message = "System overheating, shutting down at " + dt + ". Please restart the script."

			for recipient_number in recipient_numbers:
				m = client.messages.create(
        						to=recipient_number,
        						from_=twilio_number,
        						body=message
								)
				print('Max Volts Message sent to', recipient_number, 'with SID:', m.sid, '\n')
			break
		
		if textSent:
			currentTime = time.time()
			timeDifference = currentTime - textSendTime
			# if the last text was sent more than 5 minutes ago
			if timeDifference > textInterval:
				# a text is allowed to be sent
				textSent = False
				textSendTime = 0
				currentTime = 0

		# collect measurements from Arduino
		if ser.in_waiting > 0:
			
			startT = time.time()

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
			if ((voltage_value > MAX_VOLTS) and (textSent == False)):
				dt = getDateTime()
					
				message = "Voltage critically high: " + voltage + " volts. Measurement taken at " + dt

				for recipient_number in recipient_numbers:
					m = client.messages.create(
        							to=recipient_number,
        							from_=twilio_number,
        							body=message
									)
					print('Max Volts Message sent to', recipient_number, 'with SID:', m.sid, '\n')
				
				textSent = True
				textSendTime = time.time()
						
			# voltage too low
			elif ((voltage_value < MIN_VOLTS) and (textSent == False)):
				dt = getDateTime()
					
				message = "Voltage critically low: " + voltage + " volts. Measurement taken at " + dt

				for recipient_number in recipient_numbers:
					m = client.messages.create(
        							to=recipient_number,
        							from_=twilio_number,
        							body=message
									)
					print('Min Volts Message sent to', recipient_number, 'with SID:', m.sid, '\n')
					
				textSent = True
				textSendTime = time.time()
					
			# Frequency too high
			if ((freq_value > MAX_FREQ) and (textSent == False)):
				dt = getDateTime()
					
				message = "Frequency critically high: " + freq + " hertz. Measurement taken at " + dt

				for recipient_number in recipient_numbers:
					m = client.messages.create(
        							to=recipient_number,
        							from_=twilio_number,
        							body=message
									)
					print('Max Freq Message sent to', recipient_number, 'with SID:', m.sid, '\n')
					
				textSent = True
				textSendTime = time.time()
				
			# Frequency too low
			elif ((freq_value < MIN_FREQ) and (textSent == False)):
				dt = getDateTime()
					
				message = "Frequency critically low: " + freq + " hertz. Measurement taken at " + dt
				
				for recipient_number in recipient_numbers:
					m = client.messages.create(
        							to=recipient_number,
        							from_=twilio_number,
        							body=message
									)
					print('Min Freq Message sent to', recipient_number, 'with SID:', m.sid, '\n')
					
				textSent = True
				textSendTime = time.time()
			
			#Unused functionality, but a useful fragment if we want to reboot
			#if readError > maxErrors:
				#readError = 0
				#print("Rebooting")
				#os.system("python3 reboot.py")
				#client.auth_reset()
				#time.sleep(1)
				#quit()
			
			time.sleep(1)
			endT = time.time()
			print(int(endT-startT), "seconds")
