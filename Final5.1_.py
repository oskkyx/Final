from tkinter import *
from gpiozero import Motor, DigitalInputDevice, Servo, Buzzer, LED
import json
import os

# Hardware pins
servo = Servo(12, min_pulse_width=0.0008, max_pulse_width=0.0022, initial_value=-1)
sensor = DigitalInputDevice(22, pull_up=True)
motor = Motor(forward=23, backward=24, enable=18, pwm=True)
buzzer = Buzzer(17, initial_value=False)
green_led = LED(20, initial_value=False)
red_led = LED(21, initial_value=True)

# Load saved data
save_file = os.path.join(os.path.dirname(__file__), "conveyor_data.json")
try:
    with open(save_file, "r") as file:
        data = json.load(file)
except FileNotFoundError:
    data = {}

history = data.get("history", [])
count = data.get("total", 0)
accepted_count = data.get("accepted", 0)
rejected_count = data.get("rejected", 0)
box_detected = False
reject_next = False
running = False

root = Tk()
root.title("Conveyor Belt Control")
root.geometry("800x480")
speed = IntVar(value=data.get("speed", 60))
delay = IntVar(value=data.get("servo_delay", 475))

# Save counters, batches and slider settings
def save_data(value=None):
    data = {"history": history, "total": count, "accepted": accepted_count,
            "rejected": rejected_count, "speed": speed.get(), "servo_delay": delay.get()}
    try:
        with open(save_file + ".tmp", "w") as file:
            json.dump(data, file)
        os.replace(save_file + ".tmp", save_file)
        save_status.config(text="Saved", fg="green")
        return True
    except OSError:
        save_status.config(text="Save failed", fg="red")
        return False

# Motor controls
def start_motor():
    global running
    running = True
    buzzer.off()
    motor.forward(speed.get() / 100)
    green_led.on()
    red_led.off()
    status.config(text="Status: RUNNING", fg="green")

def stop_motor():
    global running
    running = False
    motor.stop()
    green_led.off()
    red_led.on()
    buzzer.on()
    root.after(1000, buzzer.off)
    status.config(text="Status: STOPPED", fg="red")

def change_speed(value):
    if running:
        motor.forward(speed.get() / 100)
    save_data()

# Reject the next box
def reject_box():
    global reject_next
    reject_next = True
    button_reject.config(text="Reject Armed")

def extend_servo():
    servo.value = 1
    root.after(900, retract_servo)

def retract_servo():
    servo.value = -1

# Update the screen
def update_counters():
    counters.config(text=f"Total: {count}   Accepted: {accepted_count}   Rejected: {rejected_count}")
    current.config(text=f"Current: Boxes #{len(history) + 1}")

def show_item(item):
    items.insert(END, f"{item['name']}: {item['total']} / {item['accepted']} / {item['rejected']}")
    items.see(END)

# Save the batch and reset counters
def new_item():
    global count, accepted_count, rejected_count, reject_next
    item = {"name": f"Boxes #{len(history) + 1}", "total": count,
            "accepted": accepted_count, "rejected": rejected_count}
    history.append(item)
    count = accepted_count = rejected_count = 0
    if save_data():
        show_item(item)
        reject_next = False
        button_reject.config(text="Reject Next Box")
    else:
        history.pop()
        count = item["total"]
        accepted_count = item["accepted"]
        rejected_count = item["rejected"]
    update_counters()

# Count each box once
def check_sensor():
    global count, accepted_count, rejected_count, reject_next, box_detected
    if sensor.is_active:
        if not box_detected:
            count += 1
            if reject_next:
                root.after(delay.get(), extend_servo)
                rejected_count += 1
                reject_next = False
                button_reject.config(text="Reject Next Box")
            else:
                accepted_count += 1
            update_counters()
            save_data()
        box_detected = True
    else:
        box_detected = False
    root.after(50, check_sensor)

# Main GUI
root.columnconfigure(0, weight=1)
root.columnconfigure(1, weight=1)
Label(root, text="Conveyor Belt Control", font=("Arial", 23)).grid(row=0, columnspan=2, pady=8)
current = Label(root, font=("Arial", 14))
current.grid(row=1, columnspan=2)
status = Label(root, text="Status: STOPPED", font=("Arial", 16), fg="red")
status.grid(row=2, columnspan=2, pady=5)
counters = Label(root, font=("Arial", 14))
counters.grid(row=3, columnspan=2, pady=10)
Button(root, text="Start", bg="green", fg="white", width=14, height=2, command=start_motor).grid(row=4, column=0, pady=5)
Button(root, text="Stop", bg="red", fg="white", width=14, height=2, command=stop_motor).grid(row=4, column=1, pady=5)
button_reject = Button(root, text="Reject Next Box", bg="orange", width=16, height=2, command=reject_box)
button_reject.grid(row=5, column=0, pady=5)
Button(root, text="New Item", width=16, height=2, command=new_item).grid(row=5, column=1, pady=5)
Scale(root, label="Conveyor Speed (% PWM)", from_=40, to=100, resolution=5, orient=HORIZONTAL, variable=speed, command=change_speed).grid(row=6, columnspan=2, sticky="ew", padx=15)
Scale(root, label="Servo Delay (ms)", from_=100, to=1500, resolution=25, orient=HORIZONTAL, variable=delay, command=save_data).grid(row=7, columnspan=2, sticky="ew", padx=15)

# Saved batches on the right
side = Frame(root, padx=8)
side.grid(row=0, column=2, rowspan=8, sticky="ns")
Label(side, text="Saved Items", font=("Arial", 16)).pack(pady=5)
Label(side, text="Total / Accepted / Rejected").pack()
scroll = Scrollbar(side)
scroll.pack(side=RIGHT, fill=Y)
items = Listbox(side, width=27, height=16, font=("Arial", 12), yscrollcommand=scroll.set)
items.pack()
scroll.config(command=items.yview)
save_status = Label(side)
save_status.pack()
for item in history:
    show_item(item)

# Save when closing
def close_gui():
    motor.stop()
    buzzer.off()
    retract_servo()
    save_data()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", close_gui)
update_counters()
check_sensor()
root.mainloop()
