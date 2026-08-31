# General Idea
This is the autonomous landing feature under development. The mechanism uses the same technology we developed for the robotics club project at school. We assume that the target is painted with an April tag. Our onboard camera will look for the target and steer towards the target.

# Detection (aprildetect.py)
This package looks for the April tag and draws a bounding box around the target.

# Steering
This part is to be worked out. Our typical apogee is 1000 ft. Flight time after deploying parachute is around 60 seconds as shown in the telemetry. The parachute is intentionally oversized to soften the landing. However, this additional lift works against steering, i.e. aerodynamic steering requires some minimum airspeed. I estimate that the rocket lands with a vertical speed of 16 ft/s (~10 MPH).
