import math

def risk(temp, vibration, voltage):
    contributions = {'temperature': max(0, temp - 90) / 10, 'vibration': max(0, vibration - 2) * 0.6, 'low_voltage': max(0, 12 - voltage) * 1.2}
    z = -3 + sum(contributions.values())
    return {'risk': 1 / (1 + math.exp(-max(-60, min(60, z)))), 'contributions': contributions}
if __name__ == '__main__':
    print(risk(105, 4, 11.5))
