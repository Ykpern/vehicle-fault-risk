from fault_model import risk
assert risk(90, 2, 12)['risk'] < risk(110, 5, 10)['risk']
assert 0 < risk(100, 3, 11)['risk'] < 1
print('Risk model tests passed')
