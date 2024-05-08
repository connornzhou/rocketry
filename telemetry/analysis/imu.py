import argparse
from matplotlib import pyplot as plt
import numpy as np
import pandas as pd

G = 9.8

parser = argparse.ArgumentParser()
parser.add_argument('filename')
args = parser.parse_args()

def usage():
	print("python imu.py <datafile.csv>")

if args.filename == "":
	usage()
	exit()

df = pd.read_csv(args.filename, delimiter=",", dtype=float)
df["dtime"] = df["time"] - df["time"][0]

fig, ax = plt.subplots()
# df.plot(x="dtime", ax = ax, y=["z","y","x"])
df.plot(x="dtime", ax = ax, y=["pressure"])
plt.show()

