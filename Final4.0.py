from tkinter import *

from gpiozero import Motor, DigitalInputDevice, Servo, Buzzer, LED

#Servo Pins
HOME = -1
REJECT = 1

servo = Servo(
	12,
	min_pulse_width=0.0008,
	max_pulse_width=0.0022,
	initial_value=HOME)

reject_next = False
accepted_count = 0
rejected_count = 0

#Sensor Pins
sensor = DigitalInputDevice(22, pull_up=True)

count = 0
box_detected = False

#Motor Pins
motor = Motor(forward=23, backward=24, enable=18, pwm=True)

#Buzzer Pin (BCM GPIO 17, physical pin 11)
buzzer = Buzzer(17, initial_value=False)

#Status LEDs (BCM GPIO 20 and 21)
green_led = LED(20, initial_value=False)
red_led = LED(21, initial_value=True)

root = Tk()
root.title("Conveyor Belt Control")
root.geometry("800x480")

# TITLE
title = Label(root, text="Conveyor Belt Control", font=("Arial", 28))
title.grid(row=0, column=0, columnspan=3, pady=20)

#FUNCTIONS
def reject_box():
    global reject_next

    reject_next = True
    button_reject.config(text="Reject Armed")

def move_servo():
    root.after(475, extend_servo)

def extend_servo():
    servo.value = REJECT
    root.after(900, retract_servo)

def retract_servo():
    servo.value = HOME

def start_motor():
    buzzer.off()
    motor.forward(0.6)
    green_led.on()
    red_led.off()
    status.config(text="Status: RUNNING", fg="green")

def stop_motor():
    motor.stop()
    green_led.off()
    red_led.on()
    #Sound the buzzer for one second without freezing the GUI
    buzzer.on()
    root.after(1000, buzzer.off)
    status.config(text="Status: STOPPED", fg="red")

def reset_counters():
    global count, accepted_count, rejected_count
    count = accepted_count = rejected_count = 0
    total.config(text="Total: 0")
    accepted.config(text="Accepted: 0")
    rejected.config(text="Rejected: 0")

def check_sensor():
    global count, box_detected, reject_next
    global accepted_count, rejected_count

    if sensor.is_active:
        if not box_detected:

            count = count + 1
            total.config(text="Total: " + str(count))

            if reject_next:
                move_servo()
                rejected_count = rejected_count + 1
                rejected.config(text="Rejected: " + str(rejected_count))

                reject_next = False
                button_reject.config(text="Reject Next Box")

            else:
                accepted_count = accepted_count + 1
                accepted.config(text="Accepted: " + str(accepted_count))

        box_detected = True

    else:
        box_detected = False

    root.after(50, check_sensor)
# STATUS
status = Label(root, text="Status: STOPPED", font=("Arial", 18), fg="red")
status.grid(row=1, column=0, columnspan=3, pady=10)

# BOX COUNTERS
total = Label(root, text="Total: 0", font=("Arial", 18))
accepted = Label(root, text="Accepted: 0", font=("Arial", 18))
rejected = Label(root, text="Rejected: 0", font=("Arial", 18))

total.grid(row=2, column=0, padx=20, pady=20)
accepted.grid(row=2, column=1, padx=20, pady=20)
rejected.grid(row=2, column=2, padx=20, pady=20)

# START AND STOP BUTTONS
button_start = Button(root, text="Start", padx=60, pady=20,
                      bg="green", fg="white",
                      command=start_motor)

button_stop = Button(root, text="Stop", padx=60, pady=20,
                     bg="red", fg="white",
                     command=stop_motor)

button_start.grid(row=3, column=0, pady=10)
button_stop.grid(row=3, column=2, pady=10)

# REJECT BUTTON
button_reject = Button(root, text="Reject Next Box",
                       padx=50, pady=20, bg="orange", command = reject_box)

button_reject.grid(row=4, column=0, columnspan=3, pady=10)

# RESET BUTTON
button_reset = Button(root, text="Reset Counters",
                      padx=50, pady=20, command=reset_counters)

button_reset.grid(row=5, column=0, columnspan=3, pady=10)

check_sensor()

root.mainloop()
