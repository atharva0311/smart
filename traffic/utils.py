import cv2
import numpy as np
from ultralytics import YOLO

# Load YOLO model once, to avoid repeated loading on each request
model = YOLO("yolov8n.pt")

# Vehicle classes and their weights (importance)
VEHICLE_CLASSES = ['car', 'motorcycle', 'truck', 'bicycle', 'bus']

# Each vehicle type is given a weight based on its size and road space usage
vehicle_weights = {
    'car': 1,
    'motorcycle': 0.5,
    'truck': 2,
    'bicycle': 0.3,
    'bus': 2
}

# Defines how quickly each vehicle type can pass through the signal
vehicle_passage_capacity = {
    'car': 1.0,         # On average, 1 car can pass per unit time
    'motorcycle': 1.5,  # Motorcycles can pass slightly faster
    'truck': 0.5,       # Trucks are slower; fewer can pass per unit time
    'bicycle': 2.0,     # Bicycles can pass very quickly
    'bus': 0.4          # Buses are slower and take more time
}

# TRAFFIC SIGNAL TIMING LIMITS

# The system can allocate a green signal time between 5 and 40 seconds.
MIN_GREEN = 5
MAX_GREEN = 40

# Define all traffic lanes (4-way intersection)
lanes = ['North', 'East', 'South', 'West']

# Initialize global variables
current_lane_index = 0 # Keeps track of which lane is currently active
green_time_remaining = 0 # Stores how many seconds are left for the current green signal


# FUNCTION: count_vehicles_by_type_yolo()

# Description:
#   - Takes a video frame as input
#   - Uses YOLOv8 model to detect objects in the frame
#   - Counts how many vehicles of each type (car, bus, etc.) are present
# Returns:
#   - A dictionary with vehicle type and corresponding count


def count_vehicles_by_type_yolo(frame):
    results = model(frame) # Run YOLOv8 detection on the frame

    # Initialize a dictionary with all vehicle types set to zero
    counts = {v: 0 for v in VEHICLE_CLASSES}

    # Loop through each detection (bounding box)
    for box in results[0].boxes:
        cls_id = int(box.cls[0])  # Get class ID of the detected object
        cls_name = model.model.names[cls_id] # Get class name (e.g., car, bus)

        # Count only if the detected object is a vehicle we care about        
        if cls_name in VEHICLE_CLASSES:
            counts[cls_name] += 1

    # Return a dictionary like {'car': 3, 'bus': 1, 'truck': 0, ...}            
    return counts


# FUNCTION 2: assign_green_time_weighted(vehicle_counts)

# This function decides how long the green light should stay ON
# based on traffic density and type of vehicles detected.

def assign_green_time_weighted(vehicle_counts):
    effective_vehicle_load = 0  # Total weighted load of vehicles

    # Go through each vehicle type and its count    
    for vehicle_type, count in vehicle_counts.items():
        weight = vehicle_weights.get(vehicle_type, 1) # Get vehicle weight
        passage_capacity = vehicle_passage_capacity.get(vehicle_type, 1.0)  # Get passage rate
 
        # Adjust the count: higher weight increases load, higher passage capacity reduces it
        adjusted_count = count * weight / passage_capacity
        effective_vehicle_load += adjusted_count # Add to total traffic load

    # If no vehicles detected → minimum green time
    if effective_vehicle_load == 0:
        return MIN_GREEN

    # Cap max scaled count to 20 for scaling
    # Limit the maximum effective load to 20 for smooth scaling    
    scaling_factor = min(effective_vehicle_load, 20) / 20

    # Formula to calculate final green time:
    # Green time = MIN_GREEN + (MAX_GREEN - MIN_GREEN) * scaling_factor
    # Example: if scaling_factor = 0.5 → time = 5 + (40-5)*0.5 = 22.5 sec    
    time_for_lane = int(MIN_GREEN + (MAX_GREEN - MIN_GREEN) * scaling_factor)

    # Ensure the time is always between min and max values
    return min(MAX_GREEN, max(MIN_GREEN, time_for_lane))


# FUNCTION 3: process_frame_for_lane(frame, lane_name)

# This function:
#   1. Identifies the current lane being processed
#   2. Detects vehicles in the camera frame
#   3. Calculates optimal green light duration
#   4. Returns results for display or control


def process_frame_for_lane(frame, lane_name):
    global current_lane_index, green_time_remaining, lanes

    # If lane name is not valid, use the current one
    if lane_name not in lanes:
        lane_name = lanes[current_lane_index]

    # Update the index of the current lane
    current_lane_index = lanes.index(lane_name)

    # Step 1: Detect and count vehicles using YOLO
    vehicle_counts = count_vehicles_by_type_yolo(frame)

    # Step 2: Calculate suitable green time for that lane
    green_time = assign_green_time_weighted(vehicle_counts)

    # Step 3: Update remaining green time for reference
    green_time_remaining = green_time

    # Step 4: Return all useful information
    return {
        "lane": lane_name,
        "vehicle_count": sum(vehicle_counts.values()),  # Total number of vehicles
        "green_time": green_time, # Total number of vehicles
        "vehicle_counts": vehicle_counts  # Detailed count per type
    }
