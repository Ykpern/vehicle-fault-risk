"""Debounced condition transitions and fault persistence."""

from fault_model import risk

def analyze(data):
    threshold=data["alert_threshold"]
    active=False
    consecutive=0
    transitions=[]
    series=[]
    for index,row in enumerate(data["samples"]):
        value=risk(row["temperature"],row["vibration"],row["voltage"])["risk"]
        series.append(value)
        if value>=threshold: consecutive+=1
        else: consecutive=0
        if consecutive>=2 and not active:
            active=True
            transitions.append({"index":index,"state":"active"})
        elif active and value<threshold*.8:
            active=False
            transitions.append({"index":index,"state":"cleared"})
    return {"scores":series,"transitions":transitions,"active":active,
            "fraction_above_limit":sum(x>=threshold for x in series)/max(1,len(series))}
