import random
from datetime import datetime, timedelta

# ------------------------------------------
# CONFIGURATION
# ------------------------------------------
buildings = ["A", "B"]
floors = range(1, 11)             # Floors F1–F10
wings = ["W1", "W2"]              # Two wings per floor
start_date = "2025-11-25"
interval_minutes = 5
output_file = "energy_data.sql"

# ------------------------------------------
# GENERATE DATA
# ------------------------------------------
start_time = datetime.strptime(start_date + " 00:00:00", "%Y-%m-%d %H:%M:%S")
end_time = start_time + timedelta(days=1)

# Initialize starting energy meter values
initial_values = {}
for b in buildings:
    for f in floors:
        for w in wings:
            # Random initial meter value between 100 and 200
            initial_values[(b, f, w)] = random.randint(100, 200)

# Function to generate next reading (small gradual increase)
def next_reading(prev):
    return prev + random.randint(1, 5)   # moderate increase

# ------------------------------------------
# WRITE OUTPUT
# ------------------------------------------
with open(output_file, "w") as file:
    current_time = start_time

    while current_time < end_time:
        ts = current_time.strftime("%Y-%m-%d %H:%M:%S")

        for b in buildings:
            for f in floors:
                for w in wings:
                    key = (b, f, w)

                    # update reading
                    reading = next_reading(initial_values[key])
                    initial_values[key] = reading

                    # location array
                    loc_array = f"ARRAY['F{f}','{w}']"

                    # SQL tuple
                    sql_tuple = f"('{b}','{ts}',{reading},{loc_array})"
                    file.write(sql_tuple + ",\n")

        current_time += timedelta(minutes=interval_minutes)

print("✅ Data generation complete! Check:", output_file)
