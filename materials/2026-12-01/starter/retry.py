def run_lookup(lookup, max_attempts):
    if type(max_attempts) is not int or max_attempts < 1:
        raise ValueError("max_attempts must be a positive integer")

    trace = []
    for attempt in range(1, max_attempts + 1):
        outcome = lookup()
        if outcome == "ok":
            trace.append((attempt, outcome, "return"))
            return "success", trace
        if outcome not in {"timeout", "busy"}:
            trace.append((attempt, outcome, "stop"))
            return "non_retryable", trace
        trace.append((attempt, outcome, "retry"))
    return "budget_exhausted", trace
