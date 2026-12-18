from tkinter import *

from gpiozero import Motor, DigitalInputDevice

#Sensor Pins
sensor = DigitalInputDevice(22, pull_up=True)

count = 0
box_detected = False

#Motor Pins
motor = Motor(forward=23, backward=24, enable=18, pwm=False)

root = Tk()
root.title("Conveyor Belt Control")
root.geometry("800x480")

# TITLE
title = Label(root, text="Conveyor Belt Control", font=("Arial", 28))
title.grid(row=0, column=0, columnspan=3, pady=20)

#FUNCTIONS
def start_motor():
    motor.forward()
    status.config(text="Status: RUNNING", fg="green")

def stop_motor():
    motor.stop()
    status.config(text="Status: STOPPED", fg="red")

def check_sensor():
    global count, box_detected

    if sensor.is_active:
        if not box_detected and motor.is_active:
            count = count + 1
            total.config(text="Total: " + str(count))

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
                       padx=50, pady=20, bg="orange")

button_reject.grid(row=4, column=0, columnspan=3, pady=10)

# RESET BUTTON
button_reset = Button(root, text="Reset Counters",
                      padx=50, pady=20)

button_reset.grid(row=5, column=0, columnspan=3, pady=10)

check_sensor()

root.mainloop()
