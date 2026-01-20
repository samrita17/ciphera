
def choose_pq_algorithm(battery_level, network_quality):
    if battery_level < 20:
        return {
            "algorithm": "Kyber512",
            "security_level": "Lightweight PQ",
            "reason": "Low battery detected"
        }

    if network_quality == "poor":
        return {
            "algorithm": "Kyber512",
            "security_level": "Lightweight PQ",
            "reason": "Unstable network"
        }

    return {
        "algorithm": "Kyber768",
        "security_level": "High PQ Security",
        "reason": "Good battery and network"
    }
