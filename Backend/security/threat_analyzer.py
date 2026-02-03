def traffic_anomaly_score(features):
    score = 0

    # Message rate anomaly
    if features.avg_rate() > 5:
        score += 1.5

    # Fast typing / bot-like
    avg_interval = features.avg_interval()
    if avg_interval is not None and avg_interval < 0.15:
        score += 1.5

    # Large messages
    if features.message_sizes and max(features.message_sizes) > 4096:
        score += 2.0

    return score
