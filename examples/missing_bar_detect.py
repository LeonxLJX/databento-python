"""Detect missing bars and timezone edge cases in 1-min timeseries."""
def detect_missing(bars):
    prev = None
    gaps = []
    for b in sorted(bars, key=lambda x: x['ts']):
        if prev and (b['ts'] - prev) > 60:
            gaps.append((prev + 60, b['ts'] - 60))
        prev = b['ts']
    return gaps

if __name__ == "__main__":
    print("Missing bar detector skeleton")
