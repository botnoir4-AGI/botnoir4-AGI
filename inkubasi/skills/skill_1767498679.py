import os, sys, requests, json, time, datetime
now = datetime.datetime.now()
sekarang = now
print('[SYSTEM] Running Strategy...')

with open('raw_intel.txt', 'r') as f:
    lines = f.readlines()

trends = []
for line in lines:
    if line not in trends:

with open('FINAL_REPORT.txt', 'w') as f:
    for trend in trends[:3]: